from app.core.config import settings
from app.providers.llm import get_provider

SUMMARY_SYSTEM = "You are a concise academic summarizer for course materials."
SUMMARY_USER_TEMPLATE = "Summarize the following chunk in 3-5 bullet points focusing on topics, difficulty, and emphasis.\n\nCHUNK:\n{chunk}"


def chunk_text(text: str, chunk_size: int) -> list[str]:
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i : i + chunk_size])
    return chunks


def summarize_text(text: str) -> str:
    if not text:
        return ""
    max_chars = settings.MAX_INPUT_CHARS
    text = text[: max_chars]
    if len(text) <= settings.CHUNK_CHARS:
        return text

    provider = get_provider()
    chunks = chunk_text(text, settings.CHUNK_CHARS)
    summaries = []
    for chunk in chunks:
        user = SUMMARY_USER_TEMPLATE.format(chunk=chunk)
        summaries.append(provider.generate_text(SUMMARY_SYSTEM, user))
    return "\n".join(summaries)
