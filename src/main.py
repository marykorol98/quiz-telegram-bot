from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher

from src.config import load_settings
from src.handlers import answer_router, category_router, quiz_router, start_router
from src.services import QuizEngine, SessionStore, load_question_bank
from src.utils import configure_logging


async def main() -> None:
    configure_logging(level=logging.INFO)

    settings = load_settings()
    question_bank = load_question_bank(settings.questions_path)
    quiz_engine = QuizEngine(question_bank)

    logger = logging.getLogger(__name__)
    logger.info("bot_started", extra={"event": "bot_started"})

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(start_router)
    dp.include_router(quiz_router)
    dp.include_router(category_router)
    dp.include_router(answer_router)

    session_store = SessionStore()
    await dp.start_polling(
        bot,
        session_store=session_store,
        question_bank=question_bank,
        quiz_engine=quiz_engine,
    )


if __name__ == "__main__":
    asyncio.run(main())
