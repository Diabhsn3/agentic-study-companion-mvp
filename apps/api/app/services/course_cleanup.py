import shutil
from pathlib import Path
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.file import File
from app.models.style_profile import StyleProfile
from app.models.mock_exam import MockExam


def delete_course_data(db: Session, course_id: int) -> None:
    files = db.query(File).filter(File.course_id == course_id).all()
    for f in files:
        try:
            Path(f.path).unlink(missing_ok=True)
        except Exception:
            pass
        try:
            Path(f.text_extract_path).unlink(missing_ok=True)
        except Exception:
            pass
    db.query(File).filter(File.course_id == course_id).delete()
    db.query(StyleProfile).filter(StyleProfile.course_id == course_id).delete()
    db.query(MockExam).filter(MockExam.course_id == course_id).delete()
    storage_dir = Path(settings.STORAGE_ROOT) / f"course_{course_id}"
    text_dir = Path(settings.TEXT_EXTRACT_ROOT) / f"course_{course_id}"
    shutil.rmtree(storage_dir, ignore_errors=True)
    shutil.rmtree(text_dir, ignore_errors=True)
