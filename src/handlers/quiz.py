from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from src.handlers.start import run_quiz_entrypoint
from src.services import SessionStore

router = Router(name="quiz")


@router.message(Command("quiz"))
async def handle_quiz(message: Message, session_store: SessionStore) -> None:
    await run_quiz_entrypoint(message, session_store, event_name="command_quiz_received")
