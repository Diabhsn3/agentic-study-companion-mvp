from pydantic import BaseModel


class FileOut(BaseModel):
    id: int
    kind: str
    filename: str
    sha256: str
    created_at: str


class FileList(BaseModel):
    items: list[FileOut]
