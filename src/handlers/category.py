from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery

from src.keyboards import answer_keyboard
from src.models import QuizState
from src.services import QuizEngine, SessionStore

router = Router(name="category")
logger = logging.getLogger(__name__)

_ALLOWED = {"movie": "Кино", "music": "Музыка"}


@router.callback_query(F.data.startswith("cat:"))
async def handle_category_selection(
    callback: CallbackQuery,
    session_store: SessionStore,
    quiz_engine: QuizEngine,
) -> None:
    user = callback.from_user
    if user is None:
        await callback.answer()
        return

    data = callback.data or ""
    _, _, raw_category = data.partition(":")

    if raw_category not in _ALLOWED:
        logger.warning(
            "category_select_invalid_callback",
            extra={
                "event": "category_select_invalid_callback",
                "user_id": user.id,
                "callback_data": data,
            },
        )
        await callback.answer("Категория недоступна. Выбери из списка.", show_alert=False)
        return

    async with session_store.get_lock(user.id):
        session = session_store.get(user.id)
        if session and session.state in {QuizState.ANSWERING, QuizState.FINISHED}:
            logger.warning(
                "category_select_stale_callback",
                extra={
                    "event": "category_select_stale_callback",
                    "user_id": user.id,
                    "state": session.state.value,
                    "callback_data": data,
                },
            )
            await callback.answer("Это старое меню. Нажми /start для новой игры.", show_alert=False)
            return

        session_store.set_category_selected(user.id, raw_category)

        selected_questions = quiz_engine.select_questions(raw_category, count=5)
        selected_ids = [q.id for q in selected_questions]
        session_store.start_quiz(user.id, raw_category, selected_ids)

        first = selected_questions[0]
        question_text = quiz_engine.format_question_text(first, index=1, total=5)

    logger.info(
        "category_selected",
        extra={"event": "category_selected", "user_id": user.id, "category": raw_category},
    )

    logger.info(
        "question_shown",
        extra={
            "event": "question_shown",
            "user_id": user.id,
            "details": f"question_id={first.id};index=1;category={raw_category}",
        },
    )

    await callback.answer()
    if callback.message is None:
        return

    await callback.message.answer(f"Категория: {_ALLOWED[raw_category]}")
    await callback.message.answer(
        question_text,
        reply_markup=answer_keyboard(first.id, first.options),
    )

