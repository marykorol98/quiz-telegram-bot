from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery

from src.keyboards import answer_keyboard, category_keyboard, play_again_keyboard
from src.models import QuizState
from src.services import QuizEngine, SessionStore

router = Router(name="answer")
logger = logging.getLogger(__name__)


@router.callback_query(F.data.startswith("ans:"))
async def handle_answer(
    callback: CallbackQuery,
    session_store: SessionStore,
    quiz_engine: QuizEngine,
) -> None:
    user = callback.from_user
    if user is None:
        await callback.answer()
        return

    data = callback.data or ""
    parts = data.split(":")
    if len(parts) != 3:
        logger.error(
            "answer_callback_invalid_format",
            extra={"event": "answer_callback_invalid_format", "user_id": user.id, "data": data},
        )
        logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
        await callback.answer("Некорректный ответ.", show_alert=False)
        return

    _, question_id, selected_raw = parts
    try:
        selected_index = int(selected_raw)
    except ValueError:
        logger.error(
            "answer_callback_invalid_format",
            extra={"event": "answer_callback_invalid_format", "user_id": user.id, "data": data},
        )
        logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
        await callback.answer("Некорректный ответ.", show_alert=False)
        return

    if selected_index < 0 or selected_index > 3:
        logger.error(
            "answer_callback_invalid_format",
            extra={"event": "answer_callback_invalid_format", "user_id": user.id, "data": data},
        )
        logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
        await callback.answer("Некорректный ответ.", show_alert=False)
        return

    async with session_store.get_lock(user.id):
        session = session_store.get(user.id)
        if session is None:
            logger.error("session_not_found_on_answer", extra={"event": "session_not_found_on_answer", "user_id": user.id})
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
            session_store.reset_to_idle(user.id)
            await callback.answer("Сессия не найдена. Нажми /start.", show_alert=False)
            return

        if session.state == QuizState.FINISHED:
            logger.warning(
                "final_screen_invalid_callback",
                extra={"event": "final_screen_invalid_callback", "user_id": user.id, "callback_data": data},
            )
            await callback.answer("Это старое меню. Нажми /start для новой игры.", show_alert=False)
            return

        if session.state != QuizState.ANSWERING or not session.question_ids:
            logger.error("session_not_found_on_answer", extra={"event": "session_not_found_on_answer", "user_id": user.id})
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
            session_store.reset_to_idle(user.id)
            await callback.answer("Сессия не найдена. Нажми /start.", show_alert=False)
            return

        if question_id in session.answered_question_ids:
            logger.warning("answer_duplicate_ignored", extra={"event": "answer_duplicate_ignored", "user_id": user.id, "question_id": question_id})
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "duplicate"})
            await callback.answer("Ответ уже принят.", show_alert=False)
            return

        if session.current_index >= len(session.question_ids):
            logger.warning("answer_stale_callback_ignored", extra={"event": "answer_stale_callback_ignored", "user_id": user.id, "question_id": question_id})
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "stale"})
            await callback.answer("Ответ уже принят или устарел.", show_alert=False)
            return

        current_question_id = session.question_ids[session.current_index]
        if question_id != current_question_id:
            logger.warning("answer_stale_callback_ignored", extra={"event": "answer_stale_callback_ignored", "user_id": user.id, "question_id": question_id})
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "stale"})
            await callback.answer("Ответ уже принят или устарел.", show_alert=False)
            return

        question = quiz_engine.get_question(question_id)
        if question is None:
            logger.error(
                "schema_validation_error",
                extra={"event": "schema_validation_error", "user_id": user.id, "question_id": question_id, "field": "id", "reason": "Question id is not found in question bank"},
            )
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "invalid"})
            session_store.reset_to_idle(user.id)
            await callback.answer("Сессия не найдена. Нажми /start.", show_alert=False)
            return

        logger.info("answer_received", extra={"event": "answer_received", "user_id": user.id, "question_id": question_id, "selected_index": selected_index})

        is_correct, correct_option = quiz_engine.evaluate_answer(question, selected_index)
        score_delta = 1 if is_correct else 0
        new_score = min(session.max_score, session.score + score_delta)

        if score_delta == 1:
            logger.info("score_updated", extra={"event": "score_updated", "user_id": user.id, "question_id": question_id, "delta": 1, "score_after": new_score})
        else:
            logger.info("score_not_changed", extra={"event": "score_not_changed", "user_id": user.id, "reason": "incorrect"})

        answered = set(session.answered_question_ids)
        answered.add(question_id)

        is_last_question = session.current_index >= len(session.question_ids) - 1
        if is_last_question:
            updated = session_store.apply_answer_result(
                user.id,
                score=new_score,
                current_index=session.current_index,
                answered_question_ids=answered,
                state=QuizState.FINISHED,
            )
        else:
            updated = session_store.apply_answer_result(
                user.id,
                score=new_score,
                current_index=session.current_index + 1,
                answered_question_ids=answered,
                state=QuizState.ANSWERING,
            )

        logger.info("answer_checked", extra={"event": "answer_checked", "user_id": user.id, "is_correct": is_correct, "score_after": updated.score})

        if is_last_question:
            logger.info("quiz_finished", extra={"event": "quiz_finished", "user_id": user.id, "final_score": updated.score})
            logger.info("quiz_scoring_finalized", extra={"event": "quiz_scoring_finalized", "user_id": user.id, "final_score": updated.score, "max_score": updated.max_score})
            logger.info("final_screen_shown", extra={"event": "final_screen_shown", "user_id": user.id, "final_score": updated.score})
            final_text = (
                "Квиз завершён!\n"
                f"Результат: {updated.score}/{updated.max_score}\n"
                f"{quiz_engine.result_comment(updated.score)}"
            )
        else:
            next_question_id = updated.question_ids[updated.current_index]
            next_question = quiz_engine.get_question(next_question_id)
            if next_question is None:
                logger.error(
                    "schema_validation_error",
                    extra={"event": "schema_validation_error", "user_id": user.id, "question_id": next_question_id, "field": "id", "reason": "Next question id is not found in question bank"},
                )
                session_store.reset_to_idle(user.id)
                await callback.answer("Сессия не найдена. Нажми /start.", show_alert=False)
                return

            logger.info("question_advanced", extra={"event": "question_advanced", "user_id": user.id, "next_index": updated.current_index})
            next_text = quiz_engine.format_question_text(next_question, index=updated.current_index + 1, total=updated.max_score)
            logger.info("question_shown", extra={"event": "question_shown", "user_id": user.id, "details": f"question_id={next_question.id};index={updated.current_index + 1};category={updated.category}"})

    if callback.message is None:
        await callback.answer()
        return

    feedback = "Верно!" if is_correct else f"Неверно. Правильный ответ: {correct_option}"
    if question.explanation:
        feedback = f"{feedback}\n{question.explanation}"

    await callback.answer()
    await callback.message.answer(feedback)

    if is_last_question:
        await callback.message.answer(final_text, reply_markup=play_again_keyboard())
        return

    await callback.message.answer(
        next_text,
        reply_markup=answer_keyboard(next_question.id, next_question.options),
    )


@router.callback_query(F.data == "play_again")
async def handle_play_again(callback: CallbackQuery, session_store: SessionStore) -> None:
    user = callback.from_user
    if user is None:
        await callback.answer()
        return

    async with session_store.get_lock(user.id):
        session = session_store.get(user.id)
        if session is None:
            await callback.answer("Сессия не найдена. Нажми /start.", show_alert=False)
            return

        if session.state != QuizState.FINISHED:
            logger.warning("play_again_stale_ignored", extra={"event": "play_again_stale_ignored", "user_id": user.id, "state": session.state.value})
            await callback.answer("Это старое меню. Нажми /start для новой игры.", show_alert=False)
            return

        logger.info("play_again_clicked", extra={"event": "play_again_clicked", "user_id": user.id})
        session_store.reset_to_idle(user.id)

    await callback.answer()
    if callback.message is None:
        return

    await callback.message.answer("Новая игра. Выбери категорию:", reply_markup=category_keyboard())
