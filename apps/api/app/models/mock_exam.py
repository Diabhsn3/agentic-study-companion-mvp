from sqlalchemy import String, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from app.db.session import Base


class MockExam(Base):
    __tablename__ = "mock_exams"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    params_json: Mapped[str] = mapped_column(Text)
    exam_json: Mapped[str] = mapped_column(Text)
    pdf_path: Mapped[str] = mapped_column(String(512))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
