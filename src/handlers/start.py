from __future__ import annotations

import logging

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from src.keyboards import category_keyboard
from src.models import QuizState
from src.services import SessionStore

router = Router(name="start")
logger = logging.getLogger(__name__)


async def run_quiz_entrypoint(
    message: Message,
    session_store: SessionStore,
    *,
    event_name: str,
) -> None:
    if message.from_user is None:
        return

    user_id = message.from_user.id
    logger.info(event_name, extra={"event": event_name, "user_id": user_id})

    async with session_store.get_lock(user_id):
        existing = session_store.get(user_id)
        was_active = bool(
            existing and existing.state in {QuizState.CATEGORY_SELECTED, QuizState.ANSWERING}
        )
        session_store.reset_to_idle(user_id)

    if was_active:
        await message.answer("Текущая игра сброшена. Начинаем заново.")

    await message.answer("Привет! Это кино-музыкальный квиз.")
    await message.answer(
        "Выбери категорию и ответь на 5 вопросов.",
        reply_markup=category_keyboard(),
    )


@router.message(CommandStart())
async def handle_start(message: Message, session_store: SessionStore) -> None:
    await run_quiz_entrypoint(message, session_store, event_name="command_start_received")


@router.message(Command("help"))
async def handle_help(message: Message) -> None:
    if message.from_user is not None:
        logger.info("command_help_received", extra={"event": "command_help_received", "user_id": message.from_user.id})

    await message.answer(
        "Доступные команды:\n"
        "/start - начать новую игру\n"
        "/quiz - сразу перейти к выбору категории\n"
        "/help - показать эту справку\n\n"
        "Выбери категорию и ответь на 5 вопросов."
    )
