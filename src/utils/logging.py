from __future__ import annotations

import logging


class EventFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        # Normalize optional fields so formatter stays stable for all records.
        if not hasattr(record, "event"):
            record.event = "-"
        if not hasattr(record, "user_id"):
            record.user_id = "-"
        if not hasattr(record, "session_id"):
            record.session_id = "-"
        if not hasattr(record, "details"):
            record.details = "-"
        return super().format(record)


def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(
        EventFormatter(
            fmt="%(asctime)s | %(levelname)s | event=%(event)s | user_id=%(user_id)s | session_id=%(session_id)s | details=%(details)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level)
    root.addHandler(handler)
