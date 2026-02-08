from pydantic import BaseModel


class MockExamCreate(BaseModel):
    num_questions: int
    mix: str
    time_minutes: int
    total_points: int


class MockExamOut(BaseModel):
    id: int
    exam_json: dict
    pdf_path: str
    created_at: str


class MockExamList(BaseModel):
    items: list[MockExamOut]
