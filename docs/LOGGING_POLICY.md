# LOGGING POLICY

## Назначение
Политика логирования для MVP кино-музыкального квиза.

## Цели логирования
- Диагностика ошибок данных и runtime-ошибок обработчиков.
- Наблюдаемость ключевых шагов пользовательского сценария.
- Возможность быстрого поиска причин инцидентов.

## Формат лога (рекомендуемый)
Поля события:
- `timestamp`
- `level`
- `event`
- `user_id` (если применимо)
- `session_id` (если есть)
- `details` (словарь с контекстом)

## Уровни и правила использования
- `DEBUG`: технические детали, полезные в dev (парсинг callback, внутренние переходы).
- `INFO`: штатные бизнес-события пользовательского сценария.
- `WARNING`: некритичные отклонения (устаревшие callback, дубликаты нажатий).
- `ERROR`: ошибки, влияющие на выполнение сценария или запуск бота.

## Какие события логировать
### INFO
- `bot_started`
- `questions_load_started`
- `questions_load_succeeded` (total, movie, music)
- `command_start_received`
- `command_quiz_received`
- `category_selected` (category)
- `question_shown` (question_id, index)
- `answer_received` (question_id, selected_index)
- `answer_checked` (is_correct, score_after)
- `question_advanced` (next_index)
- `final_screen_shown` (final_score)
- `play_again_clicked`

### WARNING
- `category_select_invalid_callback`
- `category_select_stale_callback`
- `answer_duplicate_ignored`
- `answer_stale_callback_ignored`
- `final_screen_stale_callback_ignored`

### ERROR
- `questions_load_failed` (code, details)
- `schema_validation_error` (question_id, field, reason)
- `handler_exception` (handler_name, exception_type)
- `session_not_found_on_answer`
- `invalid_callback_format`

## Логи ошибок данных
Классы ошибок данных при старте:
- `FILE_NOT_FOUND`
- `JSON_PARSE_ERROR`
- `SCHEMA_VALIDATION_ERROR`
- `DUPLICATE_ID`
- `CATEGORY_COVERAGE_ERROR`

Требования:
- Для каждой ошибки фиксировать код причины и краткий контекст.
- Ошибки данных старта логируются на `ERROR` и блокируют запуск (fail-fast).

## Логи ошибок обработчиков
При исключении в handler:
- Логировать событие `handler_exception` с уровнем `ERROR`.
- Фиксировать: имя обработчика, тип исключения, сообщение, user_id (если есть).
- Пользователю отдавать безопасное сообщение без traceback.

## Персональные данные и безопасность
- Не логировать токен бота, секреты и значения `.env`.
- Не логировать полный текст пользовательских сообщений, если это не нужно.
- При необходимости маскировать чувствительные значения в `details`.

## Ротация и хранение (MVP)
- В dev: вывод в stdout.
- В проде: stdout + сбор внешней платформой логов.
- Минимальный срок хранения для MVP: 7 дней (рекомендация).

## Acceptance Criteria (T4.2)
- Определены события и уровни логирования.
- Определены логи ошибок данных и ошибок обработчиков.
- Политика логирования зафиксирована документом `LOGGING_POLICY.md`.
