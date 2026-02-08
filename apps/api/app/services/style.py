import json
from app.providers.llm import get_provider
from app.services.summarize import summarize_text

STYLE_SYSTEM = "You are an academic assessment analyst. Output strict JSON only."

STYLE_USER_TEMPLATE = """
Analyze instructor assessment style WITHOUT reproducing past exam questions. Use the provided signals.

SYLLABUS:\n{syllabus}\n
MATERIALS_SUMMARIES:\n{materials}\n
PAST_EXAM_SIGNALS (structure only, no verbatim content):\n{past_exam_signals}\n
Return JSON with schema:
{schema}
""".strip()

STYLE_SCHEMA = {
    "language": "...",
    "question_types": [{"type": "MCQ|Short|Proof|Coding|Derivation", "share": 0.0}],
    "depth_level": "definition|conceptual|reasoning|synthesis",
    "topics_weight": [{"topic": "...", "weight": 0.0}],
    "common_traps": ["..."],
    "grading_preferences": ["..."],
    "format_rules": {"points_distribution": "...", "time_pressure": "..."},
    "style_notes": ["..."],
}


def extract_past_exam_signals(texts: list[str]) -> str:
    if not texts:
        return "No past exams provided."
    combined = "\n".join(texts)
    lines = [line.strip() for line in combined.splitlines() if line.strip()]
    total_lines = len(lines)
    question_mark = sum(1 for l in lines if "?" in l)
    points_lines = [l for l in lines if "point" in l.lower() or "pts" in l.lower()]
    mcq_lines = [l for l in lines if any(k in l.lower() for k in ["a)", "b)", "c)", "d)"])]
    return (
        f"total_lines={total_lines}; question_mark_lines={question_mark}; "
        f"points_lines={len(points_lines)}; mcq_like_lines={len(mcq_lines)}; "
        "detected_types=MCQ/Short/Proof/Coding/Derivation (heuristic); "
        "avoid verbatim content"
    )


def build_style_profile(syllabus_text: str, materials_texts: list[str], past_exam_texts: list[str]) -> dict:
    provider = get_provider()
    syllabus = summarize_text(syllabus_text)
    materials_summary = "\n".join(summarize_text(t) for t in materials_texts[:5])
    signals = extract_past_exam_signals(past_exam_texts)
    user = STYLE_USER_TEMPLATE.format(
        syllabus=syllabus,
        materials=materials_summary,
        past_exam_signals=signals,
        schema=json.dumps(STYLE_SCHEMA),
    )
    return provider.generate_json(STYLE_SYSTEM, user)
