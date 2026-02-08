from pydantic import BaseModel


class StyleProfileOut(BaseModel):
    id: int
    json: dict
    sha256_sources: str
    created_at: str
