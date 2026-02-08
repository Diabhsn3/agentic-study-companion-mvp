from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.course import Course
from app.models.mock_exam import MockExam
from app.models.user import User


def enforce_course_limit(db: Session, user: User) -> None:
    if user.is_pro:
        return
    count = db.query(Course).filter(Course.user_id == user.id).count()
    if count >= settings.FREE_MAX_COURSES:
        raise HTTPException(status_code=403, detail="Free tier allows only 1 course")


def enforce_mock_exam_limit(db: Session, user: User) -> None:
    if user.is_pro:
        return
    count = (
        db.query(MockExam)
        .join(Course, MockExam.course_id == Course.id)
        .filter(Course.user_id == user.id)
        .count()
    )
    if count >= settings.FREE_MAX_MOCK_EXAMS:
        raise HTTPException(status_code=403, detail="Free tier allows only 1 mock exam total")
