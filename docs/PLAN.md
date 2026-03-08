План разработки бота (декомпозиция)

0. Сделай git init (мы сейчас на винде) (выполнено)
Опора при выполнении: Git установлен; репозиторий инициализирован (`.git` создан), шаг зафиксирован в `README.md` и `TASKS.md`.

1. Создать структуру проекта (выполнено)
Опора при выполнении: каталоги `src`, `data`, `tests`; файлы `requirements.txt`, `.env.example`.

2. Выбрать библиотеку для Telegram-бота (выполнено)
Опора при выполнении: решение зафиксировано в `PLAN.md` (выбран `aiogram`) и `TASKS.md` (T1.3).

3. Описать формат вопроса (выполнено)
Опора при выполнении: `QUESTION_FORMAT.md`.

4. Подготовить JSON с вопросами (выполнено)
Опора при выполнении: `data/questions.json` (20 вопросов: 10 `movie`, 10 `music`), статус и проверка в `TASKS.md` (T2.2).

5. Сделать загрузку вопросов (выполнено)
Опора при выполнении: `QUESTIONS_LOADING_SPEC.md` + `QUESTION_FORMAT.md`; реализация: `src/services/questions_loader.py` и `src/services/__init__.py`.

6. Сделать команду /start (выполнено)
Опора при выполнении: `START_COMMAND_SPEC.md` + `STATE_FLOW.md`; реализация: `src/handlers/start.py`, `src/keyboards/inline.py`, `src/services/session_store.py`.

7. Сделать выбор категории (выполнено)
Опора при выполнении: `CATEGORY_SELECTION_SPEC.md` + `STATE_FLOW.md`; реализация: `src/handlers/category.py`, `src/keyboards/inline.py`, `src/services/session_store.py`.

8. Сделать показ вопроса и вариантов ответа в виде кнопок (выполнено)
Опора при выполнении: `QUESTION_PRESENTATION_SPEC.md` + `CATEGORY_SELECTION_SPEC.md`; реализация: `src/handlers/category.py`, `src/keyboards/inline.py`, `src/services/session_store.py`.

9. Сделать обработку ответа (выполнено)
Опора при выполнении: `ANSWER_PROCESSING_SPEC.md` + `STATE_FLOW.md`; реализация: `src/handlers/answer.py`, `src/services/session_store.py`, `src/keyboards/inline.py`.

10. Сделать подсчёт очков за ответы (выполнено)
Опора при выполнении: `SCORING_SPEC.md` + `ANSWER_PROCESSING_SPEC.md`; реализация: `src/handlers/answer.py`, `src/services/session_store.py`, `src/models/session.py`.

11. Сделать финальный экран с результатом (выполнено)
Опора при выполнении: `FINAL_SCREEN_SPEC.md` + `SCORING_SPEC.md`; реализация: `src/handlers/answer.py`, `src/keyboards/inline.py`, `src/services/session_store.py`.

12. Актуализировать README, добавив туда инструкцию по локальному запуску и по деплою, чтобы бот работал на других аккаунтах и устройствах после перехода по ссылке на бот (выполнено)
Опора при выполнении: `README.md` (разделы локального запуска и деплоя), статус в `TASKS.md` (T5.1, T5.2).

Решение по T1.3 (выбор Telegram-библиотеки)

Сравнение:
- aiogram: асинхронный фреймворк, удобен для state-driven сценариев с callback-кнопками, хорош для масштабирования по обработчикам.
- python-telegram-bot: более мягкий порог входа, но для нашего асинхронного сценария с активным использованием inline-кнопок и состояний менее предпочтителен.

Выбор: aiogram.
Причина: лучше подходит под архитектуру квиза со state machine и async-обработкой событий Telegram.


