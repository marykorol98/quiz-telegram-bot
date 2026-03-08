# SCORING SPEC

## Назначение
Спецификация подсчёта очков в рамках одной игровой сессии.

## Модель хранения очков в сессии
Поля сессии, связанные с подсчётом:
- `score` (`int`) — текущее количество баллов.
- `max_score` (`int`) — максимальный балл в сессии (для MVP: `5`).
- `current_index` (`int`) — индекс текущего вопроса (`0..4`).
- `answered_question_ids` (`set/list`) — защита от повторного зачёта.

Начальные значения при старте новой игры:
- `score = 0`
- `max_score = 5`
- `current_index = 0`
- `answered_question_ids = пусто`

## Правила инкремента баллов
1. Балл начисляется только при первом валидном ответе на текущий вопрос.
2. Если `selected_index == correct_index` -> `score += 1`.
3. Если `selected_index != correct_index` -> `score` не меняется.
4. Повторный callback по уже обработанному `question_id` не изменяет `score`.
5. Невалидный/устаревший callback не изменяет `score`.
6. `score` не может превышать `max_score`.

## Формула результата
- Итоговый балл: `final_score = score`.
- Процент: `final_percent = round((final_score / max_score) * 100)`.

Для MVP обязательный вывод:
- `final_score/max_score` (например, `4/5`).

## Границы и инварианты
- `0 <= score <= 5`.
- За один вопрос максимум `+1`.
- За сессию максимум `+5`.
- Изменение `score` допускается только в состоянии `answering` при обработке валидного ответа.

## Таблица примеров
- 5 правильных -> `5/5`.
- 3 правильных, 2 неправильных -> `3/5`.
- Все неправильные -> `0/5`.

## Логирование событий подсчёта
- `score_updated` (user_id, question_id, delta, score_after)
- `score_not_changed` (reason: incorrect|duplicate|invalid|stale)
- `quiz_scoring_finalized` (final_score, max_score)

## Acceptance Criteria (T3.6)
- Модель хранения очков в рамках сессии описана.
- Правила инкремента баллов описаны.
- Методика подсчёта однозначно зафиксирована документом `SCORING_SPEC.md`.
