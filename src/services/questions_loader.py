from __future__ import annotations

import json
import logging
from enum import Enum
from pathlib import Path
from typing import Any

from src.models import QuestionBankSchema, QuestionSchema

logger = logging.getLogger(__name__)


class QuestionsLoadErrorCode(str, Enum):
    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    JSON_PARSE_ERROR = "JSON_PARSE_ERROR"
    SCHEMA_VALIDATION_ERROR = "SCHEMA_VALIDATION_ERROR"
    DUPLICATE_ID = "DUPLICATE_ID"
    CATEGORY_COVERAGE_ERROR = "CATEGORY_COVERAGE_ERROR"


class QuestionsLoadError(Exception):
    def __init__(self, code: QuestionsLoadErrorCode, details: str) -> None:
        self.code = code
        self.details = details
        super().__init__(f"{code.value}: {details}")


Question = QuestionSchema
QuestionBank = QuestionBankSchema

_ALLOWED_CATEGORIES = {"movie", "music"}
_MIN_TOTAL = 20
_MIN_PER_CATEGORY = 10


def load_question_bank(path: str | Path = "data/questions.json") -> QuestionBank:
    logger.info("questions_load_started", extra={"event": "questions_load_started"})

    file_path = Path(path)
    if not file_path.exists():
        _raise_load_error(
            QuestionsLoadErrorCode.FILE_NOT_FOUND,
            f"Questions file not found: {file_path}",
        )

    raw_data = _read_json(file_path)
    questions = _validate_schema(raw_data)
    _validate_coverage(questions)

    by_category: dict[str, list[Question]] = {"movie": [], "music": []}
    for q in questions:
        by_category[q.category].append(q)

    logger.info(
        "questions_load_succeeded",
        extra={
            "event": "questions_load_succeeded",
            "total": len(questions),
            "movie": len(by_category["movie"]),
            "music": len(by_category["music"]),
        },
    )

    return QuestionBank(all_questions=questions, questions_by_category=by_category)


def _read_json(file_path: Path) -> Any:
    try:
        return json.loads(file_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        _raise_load_error(
            QuestionsLoadErrorCode.JSON_PARSE_ERROR,
            f"JSON parse error at line {exc.lineno}, col {exc.colno}: {exc.msg}",
        )


def _validate_schema(data: Any) -> list[Question]:
    if not isinstance(data, list):
        _raise_load_error(
            QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
            "Root JSON must be an array of questions",
        )

    questions: list[Question] = []
    seen_ids: set[str] = set()

    for index, item in enumerate(data):
        if not isinstance(item, dict):
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] must be an object",
            )

        qid_raw = item.get("id")
        if qid_raw is None:
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] missing 'id'",
            )
        qid = str(qid_raw).strip()
        if not qid:
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] has empty 'id'",
            )
        if qid in seen_ids:
            _raise_load_error(
                QuestionsLoadErrorCode.DUPLICATE_ID,
                f"duplicate question id: {qid}",
            )
        seen_ids.add(qid)

        category = item.get("category")
        if not isinstance(category, str) or category not in _ALLOWED_CATEGORIES:
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] has invalid category '{category}'",
            )

        question_text = item.get("question")
        if not isinstance(question_text, str) or not question_text.strip():
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] has empty 'question'",
            )

        options_raw = item.get("options")
        if not isinstance(options_raw, list) or len(options_raw) != 4:
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] must contain exactly 4 options",
            )

        options: list[str] = []
        option_set: set[str] = set()
        for opt_index, opt in enumerate(options_raw):
            if not isinstance(opt, str) or not opt.strip():
                _raise_load_error(
                    QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                    f"question[{index}] option[{opt_index}] is empty or non-string",
                )
            option_value = opt.strip()
            if option_value in option_set:
                _raise_load_error(
                    QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                    f"question[{index}] has duplicated options",
                )
            option_set.add(option_value)
            options.append(option_value)

        correct_index = item.get("correct_index")
        if not isinstance(correct_index, int) or correct_index < 0 or correct_index > 3:
            _raise_load_error(
                QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                f"question[{index}] has invalid correct_index '{correct_index}'",
            )

        explanation = item.get("explanation")
        if explanation is not None:
            if not isinstance(explanation, str) or not explanation.strip():
                _raise_load_error(
                    QuestionsLoadErrorCode.SCHEMA_VALIDATION_ERROR,
                    f"question[{index}] has invalid explanation",
                )
            explanation = explanation.strip()

        questions.append(
            Question(
                id=qid,
                category=category,
                question=question_text.strip(),
                options=options,
                correct_index=correct_index,
                explanation=explanation,
            )
        )

    return questions


def _validate_coverage(questions: list[Question]) -> None:
    total = len(questions)
    movie_count = sum(1 for q in questions if q.category == "movie")
    music_count = sum(1 for q in questions if q.category == "music")

    if total < _MIN_TOTAL:
        _raise_load_error(
            QuestionsLoadErrorCode.CATEGORY_COVERAGE_ERROR,
            f"not enough questions: required >= {_MIN_TOTAL}, got {total}",
        )

    if movie_count < _MIN_PER_CATEGORY or music_count < _MIN_PER_CATEGORY:
        _raise_load_error(
            QuestionsLoadErrorCode.CATEGORY_COVERAGE_ERROR,
            "category coverage is insufficient: "
            f"movie={movie_count}, music={music_count}, required >= {_MIN_PER_CATEGORY}",
        )


def _raise_load_error(code: QuestionsLoadErrorCode, details: str) -> None:
    logger.error(
        "questions_load_failed",
        extra={"event": "questions_load_failed", "code": code.value, "details": details},
    )
    raise QuestionsLoadError(code=code, details=details)
