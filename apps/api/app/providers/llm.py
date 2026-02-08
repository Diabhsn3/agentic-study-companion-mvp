from app.core.config import settings
from app.providers.base import LLMProvider
from app.providers.openai_provider import OpenAIProvider
from app.providers.mock_provider import MockProvider


def get_provider() -> LLMProvider:
    if settings.OPENAI_API_KEY:
        return OpenAIProvider()
    return MockProvider()
