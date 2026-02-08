from pydantic import BaseModel


class CourseCreate(BaseModel):
    name: str
    language: str
    exam_format: str
    target_difficulty: str


class CourseOut(BaseModel):
    id: int
    name: str
    language: str
    exam_format: str
    target_difficulty: str


class CourseList(BaseModel):
    items: list[CourseOut]
