# NurtureAI — Хранитель родительского спокойствия

Хранитель родительского спокойствия: голосовое интервью (3 раунда × 3 вопроса), транскрибация
Whisper «на лету», эмпатичный анализ через DeepSeek (Cloud.ru), итоговый
Markdown-отчёт и терапевтическая сказка.

> Документы: `SPEC.md` — единое согласованное ТЗ.

## Стек
- **Frontend:** Next.js 15 (App Router), React 19, Tailwind. Запуск локально.
- **Backend:** FastAPI (Python 3.11+), Whisper, ffmpeg.
- **LLM:** DeepSeek через Cloud.ru (OpenAI-совместимый API) — `foundation-models.api.cloud.ru/v1`, модель `deepseek-ai/DeepSeek-V4-Flash`.

## Быстрый старт

### Backend (порт 8000)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Windows
pip install -r requirements.txt
copy .env.example .env           # заполните CLOUDRU_API_KEY (модель; в Windows: Copy-Item)
uvicorn app.main:app --reload --port 8000
```

> ⚠️ Для транскрибации нужен **ffmpeg** в PATH. Без него `/api/transcribe` вернёт ошибку.
> Для запуска Whisper (тяжёлые ML-библиотеки) см. полные зависимости в `requirements.txt`
> (torch, transformers). В лёгком smoke-тесте сервер поднимается и без них.

### Frontend (порт 3000)
```bash
cd frontend
npm install
copy .env.local.example .env.local   # NEXT_PUBLIC_API_URL=http://localhost:8000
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

## Тесты
```bash
cd backend
.venv\Scripts\python smoke_test.py   # контракт /api/analyze (мок LLM, без сети)
```