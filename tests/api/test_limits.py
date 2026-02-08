from app.models.user import User
from app.models.course import Course
from app.models.mock_exam import MockExam
from app.services.limits import enforce_course_limit, enforce_mock_exam_limit
from app.utils.security import hash_password


def test_free_tier_course_limit(db_session):
    user = User(email="a@b.com", password_hash=hash_password("x"), is_pro=False)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    course = Course(user_id=user.id, name="C1", language="EN", exam_format="mixed", target_difficulty="easy")
    db_session.add(course)
    db_session.commit()

    raised = False
    try:
        enforce_course_limit(db_session, user)
    except Exception:
        raised = True
    assert raised


def test_free_tier_mock_exam_limit(db_session):
    user = User(email="c@d.com", password_hash=hash_password("x"), is_pro=False)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    course = Course(user_id=user.id, name="C1", language="EN", exam_format="mixed", target_difficulty="easy")
    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    exam = MockExam(course_id=course.id, params_json="{}", exam_json="{}", pdf_path="/tmp/x.pdf")
    db_session.add(exam)
    db_session.commit()

    raised = False
    try:
        enforce_mock_exam_limit(db_session, user)
    except Exception:
        raised = True
    assert raised
