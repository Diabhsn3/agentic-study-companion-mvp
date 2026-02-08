import json
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.course import Course
from app.models.file import File
from app.models.style_profile import StyleProfile
from app.models.mock_exam import MockExam
from app.schemas.mock_exam import MockExamCreate, MockExamOut, MockExamList
from app.utils.auth import get_current_user
from app.models.user import User
from app.services.limits import enforce_mock_exam_limit
from app.services.mock_exam import generate_mock_exam, apply_similarity_guard
from app.services.pdf import generate_exam_pdf
from app.services.task_queue import queue
from app.core.config import settings

router = APIRouter(prefix="/mock-exams", tags=["mock-exams"])


@router.post("/course/{course_id}", response_model=MockExamOut)
def create_mock_exam(
    course_id: int,
    payload: MockExamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    enforce_mock_exam_limit(db, current_user)
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    style = (
        db.query(StyleProfile)
        .filter(StyleProfile.course_id == course_id)
        .order_by(StyleProfile.created_at.desc())
        .first()
    )
    if not style:
        raise HTTPException(status_code=400, detail="Analyze instructor style first")

    topics = [t.get("topic") for t in json.loads(style.json).get("topics_weight", [])]
    constraints = payload.model_dump()
    exam = generate_mock_exam(json.loads(style.json), topics, constraints)

    past_exam_texts = [
        Path(f.text_extract_path).read_text(encoding="utf-8", errors="ignore")
        for f in db.query(File).filter(File.course_id == course_id, File.kind == "past_exam").all()
    ]
    exam = apply_similarity_guard(exam, past_exam_texts)

    pdf_dir = Path(settings.STORAGE_ROOT) / f"user_{current_user.id}" / f"course_{course_id}" / "mock_exams"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / f"mock_exam_{course_id}_{payload.num_questions}.pdf"
    queue.run_sync(lambda: generate_exam_pdf(exam, pdf_path))

    record = MockExam(
        course_id=course_id,
        params_json=json.dumps(constraints),
        exam_json=json.dumps(exam),
        pdf_path=str(pdf_path),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return MockExamOut(
        id=record.id,
        exam_json=exam,
        pdf_path=record.pdf_path,
        created_at=str(record.created_at),
    )


@router.get("/course/{course_id}", response_model=MockExamList)
def list_mock_exams(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    exams = db.query(MockExam).filter(MockExam.course_id == course_id).all()
    return MockExamList(items=[MockExamOut(
        id=e.id,
        exam_json=json.loads(e.exam_json),
        pdf_path=e.pdf_path,
        created_at=str(e.created_at),
    ) for e in exams])


@router.get("/{exam_id}/pdf")
def download_pdf(exam_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exam = (
        db.query(MockExam)
        .join(Course, MockExam.course_id == Course.id)
        .filter(MockExam.id == exam_id, Course.user_id == current_user.id)
        .first()
    )
    if not exam:
        raise HTTPException(status_code=404, detail="Mock exam not found")
    return FileResponse(exam.pdf_path, media_type="application/pdf", filename=Path(exam.pdf_path).name)
