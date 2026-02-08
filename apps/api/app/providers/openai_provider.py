import json
import httpx
from app.core.config import settings
from app.providers.base import LLMProvider


class OpenAIProvider(LLMProvider):
    def _headers(self):
        if not settings.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY not set")
        return {"Authorization": f"Bearer {settings.OPENAI_API_KEY}", "Content-Type": "application/json"}

    def _post(self, payload: dict) -> dict:
        with httpx.Client(timeout=60) as client:
            resp = client.post("https://api.openai.com/v1/chat/completions", headers=self._headers(), json=payload)
            resp.raise_for_status()
            return resp.json()

    def generate_json(self, system: str, user: str) -> dict:
        payload = {
            "model": settings.OPENAI_JSON_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }
        data = self._post(payload)
        content = data["choices"][0]["message"]["content"]
        return json.loads(content)

    def generate_text(self, system: str, user: str) -> str:
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        data = self._post(payload)
        return data["choices"][0]["message"]["content"]
