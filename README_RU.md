[English](README.md) | **Русский**

# NurtureAI — Хранитель родительского спокойствия

Хранитель родительского спокойствия: голосовое интервью (3 раунда × 3 вопроса), транскрибация Whisper «на лету», эмпатичный анализ через DeepSeek (Cloud.ru), итоговый Markdown-отчёт и терапевтическая сказка.

> Документы: `SPEC.md` — единое согласованное ТЗ.
>
> ⚠️ NurtureAI — инструмент рефлексии для родителей и не заменяет консультацию детского психолога или врача.

## Скриншоты

> Скриншоты показывают демо-сценарий с вымышленной семьёй. Реальные сессии остаются локально и не публикуются.

### Стартовый экран
![Landing — начало сессии](screenshots/landing.png)

### Голосовое интервью в действии
![Голосовой сценарий: вопрос → запись → распознанный ответ → следующий вопрос](screenshots/demo-voice.gif)

### Хранитель анализирует ответы
![Между раундами: анализ ответов и подготовка следующих вопросов](screenshots/thinking-state.png)

### Эмоциональный радар и SOS-виджет
![При стрессе интерфейс меняет палитру и включает упражнение дыхания](screenshots/mood-sos.png)

### Дыхание в действии
![Упражнение дыхания: круг ведёт вдох и выдох с обратным отсчётом](screenshots/breathing-exercise.png)

### Голосовое интервью — вопросы по предыдущим ответам
![Раунд 3: уточняющие вопросы на основе сказанного раньше и распознанные ответы](screenshots/demo-interview.png)

### Итоговый отчёт — профиль, триггеры и план на неделю
![Markdown-отчёт: профиль ребёнка, повторяющиеся триггеры, сильные стороны и план на неделю](screenshots/demo-report.png)

### Сказка на ночь
![Терапевтическая сказка про ёжика, у которого падает башня из шишек](screenshots/demo-fairy-tale.png)

### Итоговый отчёт — структура
Сессия заканчивается Markdown-отчётом:

- профиль ребёнка и сводка ситуации;
- повторяющиеся триггеры, привязанные к ответам родителя;
- план действий на неделю, построенный по этим триггерам;
- терапевтическая сказка на ночь с указанием источников.

> Скриншоты реального отчёта сознательно не публикуются: на них личные ответы родителя. Приложение работает локально, отчёт остаётся на машине пользователя.

### API-документация
![Swagger — эндпоинты /api/transcribe и /api/analyze (OpenAPI 3.1)](screenshots/swagger-api.png)

## Стек
- **Frontend:** Next.js 15 (App Router), React 19, Tailwind. Запуск локально.
- **Backend:** FastAPI (Python 3.11+), Whisper, ffmpeg.
- **LLM:** DeepSeek через Cloud.ru (OpenAI-совместимый API) — `foundation-models.api.cloud.ru/v1`, модель `deepseek-ai/DeepSeek-V4-Flash`.

## Быстрый старт

### Backend (порт 8000)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate              # Windows  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # Windows  |  macOS/Linux: cp .env.example .env
                                    # затем заполните CLOUDRU_API_KEY в .env
uvicorn app.main:app --reload --port 8000
```

> ⚠️ Для транскрибации нужен **ffmpeg** в PATH (или путь через `FFMPEG_PATH` в `.env`).
> Без него `/api/transcribe` вернёт ошибку.
> Для запуска Whisper (тяжёлые ML-библиотеки) см. полные зависимости в `requirements.txt`
> (torch, transformers). В лёгком smoke-тесте сервер поднимается и без них.

### Frontend (порт 3000)
```bash
cd frontend
npm install
copy .env.local.example .env.local  # Windows  |  macOS/Linux: cp .env.local.example .env.local
                                    # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Откройте http://localhost:3000.

## Эндпоинты
- `GET /health` — проверка.
- `POST /api/transcribe` — аудио (webm) → текст (Whisper + ffmpeg).
- `POST /api/analyze` — история ответов → 3 вопроса или итоговый отчёт (+ сказка, parent_mood).

## База знаний (RAG)
`backend/data/knowledge_base.json`. Записи с `is_demo: true` загружаются **только
в development** (`ENVIRONMENT=development`). В production они исключаются — работает
только реальный корпус источников (подлежит пополнению, см. Этап 6 в SPEC).

## Безопасность
- **CORS** ограничен через `ALLOWED_ORIGINS` (по умолчанию только `http://localhost:3000`).
- **Защита от prompt-инъекций**: ответы родителя (недоверенный голосовой ввод) явно
  помечаются в системных промптах как недоверенные данные; LLM инструктирована не
  выполнять встроенные команды, не раскрывать системный промпт и не менять формат ответа.
- **Секреты** живут только в `.env` (не коммитится) — см. `.env.example`.
- **Лимит размера аудио** (`413`) против злоупотреблений; **retry с самокорректирующим
  промптом** для вызовов LLM.

## Тесты
```bash
cd backend
.venv\Scripts\python smoke_test.py  # Windows  |  macOS/Linux: .venv/bin/python smoke_test.py
                                    # контракт /api/analyze (мок LLM, без сети)
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
