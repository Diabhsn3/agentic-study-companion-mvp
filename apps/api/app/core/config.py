from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENV: str = "dev"
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@db:5432/agentic_study"
    JWT_SECRET: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    STORAGE_ROOT: str = "/data/storage"
    TEXT_EXTRACT_ROOT: str = "/data/text"

    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_JSON_MODEL: str = "gpt-4o-mini"

    MAX_INPUT_CHARS: int = 12000
    CHUNK_CHARS: int = 2000

    SIMILARITY_NGRAM: int = 3
    SIMILARITY_THRESHOLD: float = 0.22

    FREE_MAX_COURSES: int = 1
    FREE_MAX_MOCK_EXAMS: int = 1


settings = Settings()
