import hashlib
import json
from app.providers.base import LLMProvider


class MockProvider(LLMProvider):
    def _hash(self, text: str) -> int:
        return int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16)

    def generate_json(self, system: str, user: str) -> dict:
        seed = self._hash(system + user)
        if "style" in (system + user).lower():
            return {
                "language": "EN",
                "question_types": [
                    {"type": "MCQ", "share": 0.5},
                    {"type": "Short", "share": 0.3},
                    {"type": "Derivation", "share": 0.2},
                ],
                "depth_level": "reasoning",
                "topics_weight": [
                    {"topic": "supervised learning", "weight": 0.4},
                    {"topic": "unsupervised learning", "weight": 0.2},
                    {"topic": "model evaluation", "weight": 0.2},
                    {"topic": "optimization", "weight": 0.2},
                ],
                "common_traps": ["confusing bias vs variance", "misreading axes"],
                "grading_preferences": ["clear reasoning", "define assumptions"],
                "format_rules": {"points_distribution": "front-loaded", "time_pressure": "moderate"},
                "style_notes": ["concise prompts", "expect brief derivations"],
            }
        return {
            "title": "Mock Exam: ML Foundations",
            "instructions": "Answer all questions. Show work for derivations.",
            "total_points": 100,
            "time_minutes": 90,
            "sections": [
                {
                    "name": "Section A",
                    "points": 50,
                    "questions": [
                        {
                            "id": "Q1",
                            "type": "MCQ",
                            "points": 10,
                            "prompt": "Which metric best measures performance on imbalanced data?",
                            "choices": ["Accuracy", "ROC-AUC", "MSE", "R^2"],
                            "answer": "B",
                            "rubric": ["B is correct; explains ranking quality"],
                            "tags": ["model evaluation"],
                        },
                        {
                            "id": "Q2",
                            "type": "Short",
                            "points": 15,
                            "prompt": "Explain the bias-variance tradeoff in one paragraph.",
                            "choices": [],
                            "answer": "Discuss under/overfitting and generalization.",
                            "rubric": ["Mentions bias, variance, generalization"],
                            "tags": ["supervised learning"],
                        },
                    ],
                }
            ],
            "similarity_risk_notes": [f"mock-seed-{seed % 1000}"]
        }

    def generate_text(self, system: str, user: str) -> str:
        return "Summary: core topics include supervised learning, evaluation, and optimization."
