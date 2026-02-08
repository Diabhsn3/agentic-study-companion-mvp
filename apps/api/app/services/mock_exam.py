import json
from app.providers.llm import get_provider
from app.services.similarity import max_similarity
from app.core.config import settings

MOCK_SYSTEM = "You are an exam generator. Output strict JSON only."

MOCK_USER_TEMPLATE = """
Generate a mock exam in the instructor's style. Do NOT copy or paraphrase past exam questions.

STYLE_PROFILE_JSON:\n{style_profile}\n
TOPICS:\n{topics}\n
CONSTRAINTS:\n{constraints}\n
Return JSON with schema:
{schema}
""".strip()

MOCK_SCHEMA = {
    "title": "...",
    "instructions": "...",
    "total_points": 0,
    "time_minutes": 0,
    "sections": [
        {
            "name": "...",
            "points": 0,
            "questions": [
                {
                    "id": "Q1",
                    "type": "MCQ|Short|Proof|Coding|Derivation",
                    "points": 0,
                    "prompt": "...",
                    "choices": ["..."],
                    "answer": "...",
                    "rubric": ["..."],
                    "tags": ["..."]
                }
            ]
        }
    ],
    "similarity_risk_notes": []
}

REWRITE_SYSTEM = "You are an exam writer. Rewrite the question to be original and dissimilar."
REWRITE_USER = """
Rewrite this question to avoid similarity. Keep same topic, type, and points.

QUESTION_JSON:\n{question}\n""".strip()


def generate_mock_exam(style_profile: dict, topics: list[str], constraints: dict) -> dict:
    provider = get_provider()
    user = MOCK_USER_TEMPLATE.format(
        style_profile=json.dumps(style_profile),
        topics=", ".join(topics),
        constraints=json.dumps(constraints),
        schema=json.dumps(MOCK_SCHEMA),
    )
    exam = provider.generate_json(MOCK_SYSTEM, user)
    return exam


def apply_similarity_guard(exam: dict, past_exam_texts: list[str]) -> dict:
    if not past_exam_texts:
        return exam

    provider = get_provider()
    notes = exam.get("similarity_risk_notes", [])
    for section in exam.get("sections", []):
        for q in section.get("questions", []):
            score = max_similarity(q.get("prompt", ""), past_exam_texts)
            if score <= settings.SIMILARITY_THRESHOLD:
                continue
            notes.append(f"{q.get('id')} similarity={score:.2f} rewrote")
            rewritten = provider.generate_json(
                REWRITE_SYSTEM,
                REWRITE_USER.format(question=json.dumps(q)),
            )
            q.update(rewritten)
            score2 = max_similarity(q.get("prompt", ""), past_exam_texts)
            if score2 > settings.SIMILARITY_THRESHOLD:
                notes.append(f"{q.get('id')} similarity still high={score2:.2f}, replaced")
                q["prompt"] = "Create an original problem testing the same concept without referencing past exam wording."
    exam["similarity_risk_notes"] = notes
    return exam
