from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate_json(self, system: str, user: str) -> dict:
        raise NotImplementedError

    @abstractmethod
    def generate_text(self, system: str, user: str) -> str:
        raise NotImplementedError
