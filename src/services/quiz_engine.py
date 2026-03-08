from __future__ import annotations

import random

from src.models import QuestionBankSchema, QuestionSchema


class QuizEngine:
    _CATEGORY_LABEL = {"movie": "Кино", "music": "Музыка"}

    def __init__(self, question_bank: QuestionBankSchema) -> None:
        self._bank = question_bank
        self._by_id: dict[str, QuestionSchema] = {q.id: q for q in question_bank.all_questions}

    def select_questions(self, category: str, count: int = 5) -> list[QuestionSchema]:
        source = self._bank.questions_by_category.get(category, [])
        if len(source) < count:
            raise ValueError(f"Not enough questions for category '{category}': need {count}, got {len(source)}")
        return random.sample(source, k=count)

    def get_question(self, question_id: str) -> QuestionSchema | None:
        return self._by_id.get(question_id)

    def evaluate_answer(self, question: QuestionSchema, selected_index: int) -> tuple[bool, str]:
        is_correct = selected_index == question.correct_index
        correct_option = question.options[question.correct_index]
        return is_correct, correct_option

    def format_question_text(self, question: QuestionSchema, index: int, total: int = 5) -> str:
        category_label = self._CATEGORY_LABEL.get(question.category, "Квиз")
        return f"Вопрос {index}/{total} ({category_label})\n\n{question.question}"

    def result_comment(self, score: int) -> str:
        if score <= 1:
            return "Есть куда расти — попробуй ещё раз!"
        if score <= 3:
            return "Хорошо! Ещё немного, и будет максимум."
        return "Отличный результат!"
