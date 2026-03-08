from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class QuizState(str, Enum):
    IDLE = "idle"
    CATEGORY_SELECTED = "category_selected"
    ANSWERING = "answering"
    FINISHED = "finished"


@dataclass
class UserSession:
    user_id: int
    state: QuizState = QuizState.IDLE
    category: str | None = None
    question_ids: list[str] = field(default_factory=list)
    current_index: int = 0
    score: int = 0
    max_score: int = 5
    answered_question_ids: set[str] = field(default_factory=set)
