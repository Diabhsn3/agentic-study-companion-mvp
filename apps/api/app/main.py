from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.api.courses import router as courses_router
from app.api.files import router as files_router
from app.api.style import router as style_router
from app.api.mock_exams import router as mock_router

app = FastAPI(title="Agentic Study Companion API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(courses_router)
app.include_router(files_router)
app.include_router(style_router)
app.include_router(mock_router)


@app.get("/health")
def health():
    return {"status": "ok"}
