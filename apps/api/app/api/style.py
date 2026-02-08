import json
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.course import Course
from app.models.file import File
from app.models.style_profile import StyleProfile
from app.schemas.style import StyleProfileOut
from app.utils.auth import get_current_user
from app.models.user import User
from app.services.style import build_style_profile
from app.utils.file_utils import sha256_text

router = APIRouter(prefix="/style", tags=["style"])


@router.post("/course/{course_id}", response_model=StyleProfileOut)
def analyze_style(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    files = db.query(File).filter(File.course_id == course_id).all()
    syllabus_files = [f for f in files if f.kind == "syllabus"]
    if not syllabus_files:
        raise HTTPException(status_code=400, detail="Syllabus required for style analysis")

    source_hash = sha256_text("".join(sorted(f.sha256 for f in files)))
    cached = (
        db.query(StyleProfile)
        .filter(StyleProfile.course_id == course_id, StyleProfile.sha256_sources == source_hash)
        .order_by(StyleProfile.created_at.desc())
        .first()
    )
    if cached:
        return StyleProfileOut(
            id=cached.id,
            json=json.loads(cached.json),
            sha256_sources=cached.sha256_sources,
            created_at=str(cached.created_at),
        )

    def load_text(f: File) -> str:
        return Path(f.text_extract_path).read_text(encoding="utf-8", errors="ignore")

    syllabus_text = "\n".join(load_text(f) for f in syllabus_files)
    materials = [load_text(f) for f in files if f.kind == "materials"]
    past_exams = [load_text(f) for f in files if f.kind == "past_exam"]

    profile = build_style_profile(syllabus_text, materials, past_exams)
    record = StyleProfile(course_id=course_id, sha256_sources=source_hash, json=json.dumps(profile))
    db.add(record)
    db.commit()
    db.refresh(record)

    return StyleProfileOut(
        id=record.id,
        json=profile,
        sha256_sources=record.sha256_sources,
        created_at=str(record.created_at),
    )


@router.get("/course/{course_id}", response_model=StyleProfileOut)
def get_latest_style(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    profile = (
        db.query(StyleProfile)
        .filter(StyleProfile.course_id == course_id)
        .order_by(StyleProfile.created_at.desc())
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="No style profile found")
    return StyleProfileOut(
        id=profile.id,
        json=json.loads(profile.json),
        sha256_sources=profile.sha256_sources,
        created_at=str(profile.created_at),
    )
