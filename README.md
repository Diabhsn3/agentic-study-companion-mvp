# Agentic Study Companion for ML/DS Courses (MVP)

An MVP freemium app that lets students upload course files and generate instructor-style mock exams without reproducing real exam questions. It analyzes assessment patterns (structure, depth, question types, points, traps), caches style profiles per course, and generates a mock exam with answer key + rubric.

**Ethics disclaimer:** Exam-style practice based on assessment patterns; does not predict or reproduce real exams.

## Screenshots (placeholders)
- `docs/screenshot-login.png`
- `docs/screenshot-dashboard.png`

## One-Command Local Run
1. `cp .env.example .env`
2. `docker compose up --build`
3. Open `http://localhost:3000`

## Environment Variables
- `JWT_SECRET` (required)
- `OPENAI_API_KEY` (optional; if empty, MockProvider used)
- `OPENAI_MODEL` (default `gpt-4o-mini`)
- `OPENAI_JSON_MODEL` (default `gpt-4o-mini`)
- `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`)

## Architecture
```
+------------------+     HTTP     +---------------------+
|  Next.js Web     |  <-------->  |  FastAPI Backend    |
|  /apps/web       |              |  /apps/api          |
+------------------+              +---------------------+
          |                                   |
          |                          Postgres |  Local FS
          v                                   v
   JWT auth + UI                     users/courses/files
```

## Safety & Ethics
- Past exams are used only for structure signals; prompts forbid copying.
- Similarity Guard rejects/rewrites questions that are too close to past exams.
- Visible disclaimer in UI and README.
- No chat UI; all LLM calls are button-triggered.

## Repo Layout
```
/apps/web        Next.js (App Router) + Tailwind
/apps/api        FastAPI + SQLAlchemy + Alembic
/packages/shared Shared Zod schemas
/infra           Docker Compose + db init
```

## Core Features
- Upload syllabus, course materials, and optional past exams
- Analyze instructor style (cached by source hash)
- Generate mock exam + answer key + rubric
- Free tier limits (1 course + 1 mock exam total)
- Pro-ready `is_pro` flag in `users`
- Similarity Guard to avoid reproducing past exam text

## Demo Data
- `apps/api/demo/sample_syllabus.txt` (non-copyrighted)
- `apps/api/scripts/seed_demo.py` creates demo user/course

## API Quick Endpoints
- `POST /auth/register`, `POST /auth/login`
- `GET /courses`, `POST /courses`, `DELETE /courses/{id}`
- `POST /files/course/{id}`
- `POST /style/course/{id}`
- `POST /mock-exams/course/{id}`, `GET /mock-exams/{id}/pdf`

## Tests
From `apps/api`:
- `pytest -q`

## Notes
- Style profile is cached per source hash.
- Similarity threshold configurable in settings.
