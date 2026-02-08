from pathlib import Path
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.course import Course
from app.models.file import File
from app.utils.security import hash_password
from app.utils.file_utils import ensure_dir, sha256_file
from app.services.extraction import extract_text
from app.core.config import settings


def run():
    db: Session = SessionLocal()
    email = "demo@example.com"
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        print("Demo user already exists")
        return

    user = User(email=email, password_hash=hash_password("demo123"))
    db.add(user)
    db.commit()
    db.refresh(user)

    course = Course(
        user_id=user.id,
        name="ML Foundations",
        language="EN",
        exam_format="mixed",
        target_difficulty="medium",
    )
    db.add(course)
    db.commit()
    db.refresh(course)

    syllabus_src = Path(__file__).parent.parent / "demo" / "sample_syllabus.txt"
    user_dir = Path(settings.STORAGE_ROOT) / f"user_{user.id}" / f"course_{course.id}" / "syllabus"
    ensure_dir(user_dir)
    file_path = user_dir / "sample_syllabus.txt"
    file_path.write_text(syllabus_src.read_text(encoding="utf-8"), encoding="utf-8")

    file_hash = sha256_file(file_path)
    text_dir = Path(settings.TEXT_EXTRACT_ROOT) / f"course_{course.id}"
    ensure_dir(text_dir)
    text_path = text_dir / f"{file_hash}.txt"
    text = extract_text(file_path)
    text_path.write_text(text, encoding="utf-8")

    record = File(
        course_id=course.id,
        kind="syllabus",
        filename="sample_syllabus.txt",
        path=str(file_path),
        text_extract_path=str(text_path),
        sha256=file_hash,
    )
    db.add(record)
    db.commit()
    print("Seeded demo user: demo@example.com / demo123")


if __name__ == "__main__":
    run()
