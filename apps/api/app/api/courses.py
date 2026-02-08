from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseOut, CourseList
from app.utils.auth import get_current_user
from app.models.user import User
from app.services.limits import enforce_course_limit
from app.services.course_cleanup import delete_course_data

router = APIRouter(prefix="/courses", tags=["courses"])


@router.post("", response_model=CourseOut)
def create_course(payload: CourseCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    enforce_course_limit(db, current_user)
    course = Course(
        user_id=current_user.id,
        name=payload.name,
        language=payload.language,
        exam_format=payload.exam_format,
        target_difficulty=payload.target_difficulty,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return CourseOut(
        id=course.id,
        name=course.name,
        language=course.language,
        exam_format=course.exam_format,
        target_difficulty=course.target_difficulty,
    )


@router.get("", response_model=CourseList)
def list_courses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    courses = db.query(Course).filter(Course.user_id == current_user.id).all()
    return CourseList(items=[CourseOut(
        id=c.id, name=c.name, language=c.language, exam_format=c.exam_format, target_difficulty=c.target_difficulty
    ) for c in courses])


@router.delete("/{course_id}")
def delete_course(course_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id, Course.user_id == current_user.id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    delete_course_data(db, course.id)
    db.delete(course)
    db.commit()
    return {"status": "deleted"}
