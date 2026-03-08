from __future__ import annotations

import asyncio
from dataclasses import replace

from src.models import QuizState, UserSession


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[int, UserSession] = {}
        self._locks: dict[int, asyncio.Lock] = {}

    def get(self, user_id: int) -> UserSession | None:
        return self._sessions.get(user_id)

    def get_lock(self, user_id: int) -> asyncio.Lock:
        lock = self._locks.get(user_id)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[user_id] = lock
        return lock

    def reset_to_idle(self, user_id: int) -> UserSession:
        session = UserSession(user_id=user_id, state=QuizState.IDLE)
        self._sessions[user_id] = session
        return session

    def set_state(self, user_id: int, state: QuizState) -> UserSession:
        current = self._sessions.get(user_id) or UserSession(user_id=user_id)
        updated = replace(current, state=state)
        self._sessions[user_id] = updated
        return updated

    def set_category_selected(self, user_id: int, category: str) -> UserSession:
        current = self._sessions.get(user_id) or UserSession(user_id=user_id)
        updated = replace(
            current,
            state=QuizState.CATEGORY_SELECTED,
            category=category,
            question_ids=[],
            current_index=0,
            score=0,
            max_score=5,
            answered_question_ids=set(),
        )
        self._sessions[user_id] = updated
        return updated

    def start_quiz(self, user_id: int, category: str, question_ids: list[str]) -> UserSession:
        current = self._sessions.get(user_id) or UserSession(user_id=user_id)
        updated = replace(
            current,
            state=QuizState.ANSWERING,
            category=category,
            question_ids=question_ids,
            current_index=0,
            score=0,
            max_score=5,
            answered_question_ids=set(),
        )
        self._sessions[user_id] = updated
        return updated

    def apply_answer_result(
        self,
        user_id: int,
        *,
        score: int,
        current_index: int,
        answered_question_ids: set[str],
        state: QuizState,
    ) -> UserSession:
        current = self._sessions.get(user_id)
        if current is None:
            current = UserSession(user_id=user_id)

        bounded_score = min(max(score, 0), current.max_score)

        updated = replace(
            current,
            score=bounded_score,
            current_index=current_index,
            answered_question_ids=answered_question_ids,
            state=state,
        )
        self._sessions[user_id] = updated
        return updated
