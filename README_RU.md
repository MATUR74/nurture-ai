[English](README.md) | **Русский**

# NurtureAI — Хранитель родительского спокойствия

Хранитель родительского спокойствия: голосовое интервью (3 раунда × 3 вопроса), транскрибация Whisper «на лету», эмпатичный анализ через DeepSeek (Cloud.ru), итоговый Markdown-отчёт и терапевтическая сказка.

> Документы: `SPEC.md` — единое согласованное ТЗ.
>
> ⚠️ NurtureAI — инструмент рефлексии для родителей и не заменяет консультацию детского психолога или врача.

## Скриншоты

### Стартовый экран
![Landing — начало сессии](screenshots/landing.png)

### Голосовое интервью — транскрипция на лету
![Вопрос с распознанным текстом ответа](screenshots/question-transcription.png)

### Хранитель анализирует ответы
![Между раундами: анализ ответов и подготовка следующих вопросов](screenshots/thinking-state.png)

### Эмоциональный радар и SOS-виджет
![При стрессе интерфейс меняет палитру и включает упражнение дыхания](screenshots/mood-sos.png)

### Дыхание в действии
![Упражнение дыхания: круг ведёт вдох и выдох с обратным отсчётом](screenshots/breathing-exercise.png)

### Финал сессии — динамические вопросы
![Раунд 3: вопросы с учётом всех ответов и кнопка отчёта](screenshots/round3-final.png)

### Итоговый отчёт
![Markdown-отчёт: профиль ребёнка, триггеры, план действий](screenshots/report.png)

### Анализ с опорой на источники
![Анализ триггеров со ссылкой на А.С. Макаренко и план действий на неделю](screenshots/report-triggers.png)

### Сказка для ребёнка
![Терапевтическая сказка на ночь — персонажи отражают ситуацию ребёнка; над ней — указание источника (Макаренко, 1937)](screenshots/fairy-tale.png)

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
