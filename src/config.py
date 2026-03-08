from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    bot_token: str
    questions_path: str = "data/questions.json"


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is not set")

    questions_path = os.getenv("QUESTIONS_PATH", "data/questions.json").strip()
    return Settings(bot_token=token, questions_path=questions_path)
