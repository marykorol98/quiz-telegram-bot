from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


INPUT_FILE = Path("СОДЕРЖАНИЕ_ЧАТА.jsonl")
OUTPUT_FILE = Path("СОДЕРЖАНИЕ_ЧАТА.md")


@dataclass
class ChatMessage:
    index: int
    role: str
    phase: str | None
    timestamp: str | None
    text: str


def extract_text(content: Iterable[dict]) -> str:
    parts: list[str] = []
    for item in content:
        text = item.get("text")
        if text:
            parts.append(text.strip())
    return "\n\n".join(part for part in parts if part).strip()


def is_instruction_blob(role: str, text: str) -> bool:
    if role == "developer":
        return True
    normalized = text.strip()
    return normalized.startswith("# AGENTS.md instructions for") and "<environment_context>" in normalized


def format_timestamp(timestamp: str | None) -> str:
    if not timestamp:
        return "Время не указано"
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        return timestamp
    return parsed.strftime("%Y-%m-%d %H:%M:%S %z")


def role_title(message: ChatMessage) -> str:
    if message.role == "user":
        return "Пользователь"
    if message.role == "assistant":
        return "Агент"
    return message.role.capitalize()


def load_messages(path: Path) -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    with path.open("r", encoding="utf-8") as source:
        for line in source:
            record = json.loads(line)
            if record.get("type") != "response_item":
                continue

            payload = record.get("payload", {})
            if payload.get("type") != "message":
                continue

            role = payload.get("role", "")
            text = extract_text(payload.get("content", []))
            if not text or is_instruction_blob(role, text):
                continue

            messages.append(
                ChatMessage(
                    index=len(messages) + 1,
                    role=role,
                    phase=payload.get("phase"),
                    timestamp=record.get("timestamp"),
                    text=text,
                )
            )
    return messages


def render_markdown(messages: list[ChatMessage]) -> str:
    lines = [
        "# Экспорт диалога",
        "",
        f"- Источник: `{INPUT_FILE.name}`",
        f"- Сообщений в выгрузке: {len(messages)}",
        "- Включены только текстовые сообщения пользователя и агента.",
        "- Исключены служебные инструкции, дубли `event_msg`, tool calls и reasoning.",
        "",
    ]

    for message in messages:
        align = "right" if message.role == "user" else "left"
        lines.extend(
            [
                f'<div align="{align}">',
                "",
                f"<sub>#{message.index} • {format_timestamp(message.timestamp)}</sub>",
                "",
                f"### {role_title(message)}",
                "",
                message.text,
                "",
                "</div>",
                "",
            ]
        )

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    messages = load_messages(INPUT_FILE)
    OUTPUT_FILE.write_text(render_markdown(messages), encoding="utf-8")
    print(f"Exported {len(messages)} messages to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
