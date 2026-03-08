from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class QuestionSchema:
    id: str
    category: str
    question: str
    options: list[str]
    correct_index: int
    explanation: str | None = None


@dataclass(frozen=True)
class QuestionBankSchema:
    all_questions: list[QuestionSchema]
    questions_by_category: dict[str, list[QuestionSchema]]
