from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File as UploadFileType, Form
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.course import Course
from app.models.file import File
from app.schemas.file import FileList, FileOut
from app.utils.auth import get_current_user
from app.models.user import User
from app.utils.file_utils import ensure_dir, sha256_file
from app.services.extraction import extract_text

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/course/{course_id}", response_model=FileOut)
def upload_file(
    course_id: int,
    kind: str = Form(...),
    upload: UploadFile = UploadFileType(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if kind not in {"syllabus", "materials", "past_exam"}:
        raise HTTPException(status_code=400, detail="Invalid kind")

    user_dir = Path(settings.STORAGE_ROOT) / f"user_{current_user.id}" / f"course_{course_id}" / kind
    ensure_dir(user_dir)
    file_path = user_dir / upload.filename
    with file_path.open("wb") as f:
        f.write(upload.file.read())

    file_hash = sha256_file(file_path)
    text_dir = Path(settings.TEXT_EXTRACT_ROOT) / f"course_{course_id}"
    ensure_dir(text_dir)
    text_path = text_dir / f"{file_hash}.txt"
    text = extract_text(file_path)
    text_path.write_text(text, encoding="utf-8")

    record = File(
        course_id=course_id,
        kind=kind,
        filename=upload.filename,
        path=str(file_path),
        text_extract_path=str(text_path),
        sha256=file_hash,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return FileOut(
        id=record.id,
        kind=record.kind,
        filename=record.filename,
        sha256=record.sha256,
        created_at=str(record.created_at),
    )


@router.get("/course/{course_id}", response_model=FileList)
def list_files(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    files = db.query(File).filter(File.course_id == course_id).all()
    return FileList(items=[FileOut(
        id=f.id,
        kind=f.kind,
        filename=f.filename,
        sha256=f.sha256,
        created_at=str(f.created_at),
    ) for f in files])
