# 📘 NurtureAI — Единое Техническое Задание (SPEC)

**Версия:** 1.0
**Статус:** Согласовано (объединяет `plan.md`, `checklist-agent-architecture.md`, `SKILL.md`, `Promt my.txt`)

---

## 1. Источник правды и приоритеты

| № | Правило |
|---|---------|
| 1 | **`plan.md` (NurtureAI — Parenting Copilot) — источник истины** по продукту, домену и стеку. |
| 2 | `checklist-agent-architecture.md` — **только техническая база**: аудио, Whisper, ffmpeg, требования Hugging Face. НЕ источник домена «созвон с клиентом». |
| 3 | Стек — **только** как согласовано ниже. ❌ No Anthropic, ❌ No LangGraph/Claude, ❌ No Vercel. |
| 4 | LLM — **DeepSeek через Cloud.ru** (OpenAI-совместимый API), не Anthropic. |
| 5 | Родительский кейс: эмпатичный AI-хранитель для родителей (созвонная семантика из чеклиста исключена). |
| 6 | Доп. фичи (RAG, сказкотерапия, эмоциональный радар) — обязательны к реализации. |

---

## 2. Продукт и пользовательский сценарий

**NurtureAI** — AI-агент (хранитель родительского спокойствия), помогающий через **голосовое общение** разобраться с трудностями воспитания. Пользователь наговаривает переживания, система транскрибирует аудио на лету, LLM (DeepSeek) выступает эмпатичным детским психологом и в конце формирует Markdown-отчёт со сказкой.

**Сессия = 3 раунда × 3 вопроса (максимум 9 вопросов).**

### Раунд 1 — Погружение (захардкожены на фронтенде)
1. «Расскажите немного о вашем ребенке: сколько ему лет, чем он увлекается и какой у него в целом характер?»
2. «С какой главной трудностью в воспитании вы сейчас сталкиваетесь (например: гаджеты, истерики, нежелание учиться, сон)?»
3. «Опишите любую недавнюю ситуацию, когда вы чувствовали себя абсолютно счастливым родителем рядом с ним.»

### Раунды 2–3 — Динамические вопросы от DeepSeek
После ответов каждого раунда фронтенд шлёт их на `/api/analyze`. DeepSeek анализирует и возвращает 3 новых уточняющих вопроса (раунды 2–3) или итоговый Markdown (финал).

### Финал — Markdown-документ
- 🧒 **Профиль ребёнка и ситуации** (Summary)
- 🎯 **Анализ триггеров** (почему возникает проблема)
- 💡 **План действий (3–5 практических шагов)** на ближайшую неделю
- 🧘♀️ **Слова поддержки** (эмпатичное завершение)
- 📖 **Сказка** (сказкотерапия — по п. 5.3)
- 📚 **Источники** (сноски на факты из базы знаний, где применимо)

---

## 3. Стек (финальный, согласованный)

| Слой | Технология | Запуск |
|------|-----------|--------|
| **Frontend** | Next.js 15 (App Router) + React + TypeScript + Tailwind CSS | ЛОКАЛЬНО (`next dev`), ❌ без Vercel |
| **Backend** | Python 3.11 + FastAPI + Uvicorn | Локально (порт 8000) → позже HF Spaces (7860) |
| **LLM** | DeepSeek (Cloud.ru), OpenAI-совместимый API через `openai` SDK | Внешний API |
| **ASR** | Whisper (`openai/whisper-small`, fallback: `base`/`tiny`), локально | На бэкенде, CPU |
| **Аудио** | ffmpeg (webm/ogg → wav 16 kHz mono) | На бэкенде |
| **RAG** | Локальный векторный/поисковый индекс (FAISS или in-memory) | На бэкенде |
| **Хранилище сессий** | In-memory (dict) для MVP; пометка о переходе на SQLite/Redis для релиза | — |

---

## 4. Интеграция DeepSeek (Cloud.ru)

> ⚠️ **Подтверждено рабочим примером Cloud.ru:** актуальный `base_url` — `https://foundation-models.api.cloud.ru/v1`, модель — `deepseek-ai/DeepSeek-V4-Flash`. Параметры: `temperature=0.5`, `max_tokens=2500`.

```python
import os
from openai import AsyncOpenAI

client = AsyncOpenAI(
    api_key=os.getenv("CLOUDRU_API_KEY"),
    base_url=os.getenv("CLOUDRU_BASE_URL", "https://foundation-models.api.cloud.ru/v1"),
)

async def ask_deepseek(system: str, user: str) -> str:
    resp = await client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "deepseek-ai/DeepSeek-V4-Flash"),
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.5,
        max_tokens=2500,
    )
    return resp.choices[0].message.content
```

**Системный промпт (психолог):**
> «Ты — эмпатичный и профессиональный детский психолог. Твоя задача — помочь родителю разобраться с трудностями в воспитании. Проанализируй ответы родителя и задай 3 новых глубоких, уточняющих вопроса. Не давай пока советов, только задавай вопросы, чтобы копнуть в суть проблемы. Тон: поддерживающий, безоценочный, теплый.»

**Правила надёжности JSON:** LLM-ответы парсим в схему (Pydantic). При ошибке парсинга — повторный запрос с исправленной инструкцией (max 2 retry) с ошибкой формы `{"questions": [...]}` (раунд < 3) или `{"final_markdown": "...", "parent_mood": "...", "fairy_tale": "..."}` (финал).

**Вызов идёт через `chat.completions.create`** (OpenAI-совместимый), как подтверждено в доках `openai-python`.

---

## 5. Дополнительные фичи (обязательные)

### 5.1 Эмоциональный радар
- LLM возвращает поле `parent_mood` (`calm` / `stressed` / `exhausted` / ...).
- Если `stressed`/`exhausted` → фронтенд плавно меняет акцентные цвета на успокаивающие (лавандовый/мятный) и показывает **SOS-виджет** (анимация глубокого дыхания, 30 сек), прежде чем родитель ответит на следующий вопрос.

### 5.2 База знаний (RAG) — 🚫 НЕ ФЕЙК
> **Согласовано:** боевая эксплуатация работает **только на реальных, проверяемых источниках**. Демо/мок — исключительно для тестов разработки и изолированы.

- Корпус: **5–10 настоящих свободных/лицензионных выдержек** по детской психологии (public domain, гос.-лицензионные, открытые материалы).
- Каждый факт несёт атрибут источника (автор / книга / ссылка) → попадает в итоговый MD как сноска.
- Записи имеют флаг `is_demo`.
  - `ENVIRONMENT=production` → демо-записи **не загружаются**.
  - `ENVIRONMENT=development` → доступны для smoke-тестов поиска и подачи контекста.
- **Правило DeepSeek:** «опирайся только на факты из предоставленного контекста; если факта нет в контексте — это общая рекомендация без ссылки на источник; не выдумывай цитаты и авторов».
- Ценный контекст: **реальные ответы родителя** из сессии добавляются в контекст.
- Аудит источников — отдельная задача этапа 6 (подбор и разметка свободных текстов).

> **✅ Этап 6 ВЫПОЛНЕН.** Реальный корпус добавлен:
> - **15 записей** из А.С. Макаренко, «Лекции о воспитании детей» (1937,
>   Викитека, общественное достояние): авторитет и его ложные виды,
>   дисциплина, требование, капризы/вседозволенность, игрушки, игра,
>   послушание, сиблинги, личный пример, наказания/подкуп и др.
>   Полный текст источника: `backend/data/makarenko_full.txt`.
> - **3 demo-записи** (is_demo=true) — темы «сон», «гаджеты», «эмоциональная
>   регуляция» (у классиков их нет; будут заменены современным свободным
>   источником, когда найдём).
> - Поиск улучшен лёгким русским стеммингом (`app/rag.py`: `_stem`,
>   `_variants`) — «капризничает» находит «капризы», «истерики» → «истерика».
> - Проверено: production-gating (15 реальных, demo исключены), живой вызов
>   DeepSeek с RAG-контекстом — вопросы релевантны, mood определяется.
> - Кандидаты на добор: Ушинский К.Д., Выготский Л.С. (public domain).

### 5.3 Сказкотерапия
- В итоговом MD — терапевтическая сказка для ребёнка по выявленной проблеме (например, «про зайчика, который не хотел чистить зубы») для чтения на ночь.

---

## 6. Архитектура Бэкенда (FastAPI)

### 6.1 Структура
```
backend/
├── app/
│   ├── main.py            # FastAPI app, lifespan (загрузка Whisper), CORS, роутеры
│   ├── config.py          # pydantic-settings (env: CLOUDRU_API_KEY, CLOUDRU_BASE_URL, ...)
│   ├── asr.py             # Whisper pipeline (lru_cache) + ffmpeg webm→wav
│   ├── llm.py             # AsyncOpenAI-клиент DeepSeek + parse_json / retry
│   ├── rag.py             # база знаний, поиск фактов, загрузка корпуса (env gating)
│   ├── schemas.py         # Pydantic модели (API-контракты + LLM-схема ответа)
│   ├── sessions.py        # in-memory SessionManager
│   └── routers/
│       ├── transcribe.py  # POST /api/transcribe
│       └── analyze.py     # POST /api/analyze
├── data/
│   └── knowledge_base.json # реальный корпус (автор, книга, text, is_demo)
├── requirements.txt
├── Dockerfile             # для HF Spaces (позже)
└── .env.example
```

### 6.2 Endpoints / Контракты

**`POST /api/transcribe`**
- Request: `multipart/form-data`, поле `audio_file` (webm/ogg от MediaRecorder).
- Обработка: сохранить во временный файл → ffmpeg в wav (16 kHz, mono) → Whisper → удалить temp.
- Response `200`: `{ "text": "..." }`
- Response `400`: `{ "detail": "..." }`

**`POST /api/analyze`**
- Request JSON:
```json
{
  "round": 2,
  "history": [
    {"question": "Расскажите о ребенке...", "answer": "Моему сыну 5 лет..."},
    {"question": "...", "answer": "..."}
  ]
}
```
- Обработка: собрать контекст (история + RAG-факты) → DeepSeek → валидация JSON.
- Response `200` (раунд < 3):
```json
{ "questions": ["В1", "В2", "В3"], "parent_mood": "stressed" }
```
### 6.3 Whisper (asr.py) — готовая схема
```python
from functools import lru_cache
from transformers import pipeline

@lru_cache(maxsize=1)
def get_pipeline():
    return pipeline(
        "automatic-speech-recognition",
        model="openai/whisper-small",
        device="cpu",
        chunk_length_s=30,
    )
```
- Транскрипция: `pipeline(wav_path, generate_kwargs={"language": "ru", "task": "transcribe"})`.
- Если `whisper-small` медленный → fallback-модель через env `WHISPER_MODEL`.

### 6.4 Критичные требования (сохраняем из чеклиста)
- `numpy<2` (PyTorch 2.1 совместим с NumPy 1.x).
- ffmpeg обязателен (webm→wav).
- Whisper загружается один раз в lifespan.
- Temp-файлы удаляются в `finally`.
- FastAPI form/upload-fields через `Annotated[UploadFile, File()]` / `Form()`.

---

## 7. Фронтенд (Next.js 15, локально)

### 7.1 Структура (костяк)
```
frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx            # Landing — «Начать сессию»
│   ├── session/page.tsx    # Интервью (3 раунда × 3 вопроса)
│   └── results/page.tsx    # Итоговый Markdown + скачивание .md
├── components/
│   ├── landing-hero.tsx
│   ├── question-card.tsx   # вопрос + превью транскрипции «на лету» + лоадер
│   ├── audio-recorder.tsx  # MediaRecorder
│   ├── round-indicator.tsx # прогресс раунда
│   ├── mood-radar.tsx      # эмоциональный радар (смена палитры)
│   ├── sos-breathing.tsx   # SOS-виджет (30 сек дыхания)
│   └── results-view.tsx    # Markdown + download
├── lib/
│   ├── api.ts              # fetch-клиент, NEXT_PUBLIC_API_URL
│   └── types.ts
├── tailwind.config.ts
└── package.json
```

### 7.2 Логика
- **Landing:** краткое описание → «Начать сессию».
- **Раунд 1:** 3 захардкоженных вопроса.
- **Транскрипция на лету:** как только пользователь записал ответ — аудио **сразу** на `/api/transcribe`; под вопросом — скелетон/лоадер «Распознавание голоса…», затем появляется текст.
- **Переход между раундами:** после 3 ответов — сборка истории → `POST /api/analyze` → показать 3 новых вопроса (раунды 2–3).
- **Финал:** получить `final_markdown` + `fairy_tale` → показать, кнопка «Скачать .md» (Blob download).
- **Эмоциональный радар:** по `parent_mood` сменить палитру, при `stressed` показать SOS-виджет.

### 7.3 Конфиг
- `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 8. Дизайн (по SKILL.md — frontend-design)

**Стиль: Light Modern & Trustful.** Задача — вызвать доверие, спокойствие, технологичность; не выглядеть шаблонно.

- **Subject grounding:** продукт — «тёплый доверительный хранитель родительского спокойствия». Опора дизайна — домашний/семейный уют + спокойная психологическая работа.
- **Палитра (якорь):**
  - Фон: приглушённый песочный беж `#EFE2CA`
  - Поверхности: тёплый крем `#FDF9F0`, мягкие тени (`shadow-sm`/`shadow-md`)
  - Акцент: терракота/карамель `#C4643A` (осн.) / шалфей `#8FA98F` (режим «stressed»)
  - Текст: тёплый кофе `#4A3B2E`, вторичный — серо-беж `#8A7A66`
- **Формы:** скругления `rounded-2xl`/`rounded-xl`, воздух (padding), крупная типографика.
- **Signature-элемент:** тёплый «радар настроения» — круглый индикатор, плавно меняющий акцент по `parent_mood` (едва ли не единственная «яркая» деталь; остальное — спокойно и дисциплинированно).
- **UX транскрибации:** состояние загрузки **внутри** карточки вопроса (лоадер «Распознавание голоса…»).
- **Качество (quality floor):** responsive до mobile, видимый keyboard focus, уважение `prefers-reduced-motion`.
- Финальный self-critique по SKILL (осмотреться, убрать лишнее — «one accessory off before leaving»).

---

## 9. Окружение и переменные

### Backend `.env`
```
CLOUDRU_API_KEY=...
CLOUDRU_BASE_URL=https://foundation-models.api.cloud.ru/v1   # подтверждено Cloud.ru
LLM_MODEL=deepseek-ai/DeepSeek-V4-Flash                      # подтверждено Cloud.ru
WHISPER_MODEL=openai/whisper-small
ENVIRONMENT=development                     # development | production (gates demo-корпус)
MAX_AUDIO_DURATION_SECONDS=120
ALLOWED_ORIGINS=http://localhost:3000
```

### Frontend `.env.local`
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### .gitignore
`.env`, `node_modules/`, `.next/`, `__pycache__/`, `*.pyc`, `backend/.venv/`

---

## 10. Деплой (позже, НЕ сейчас)

- **Backend:** Hugging Face Spaces (Docker), порт 7860, `huggingface-cli` (login → repo create → upload → secrets `CLOUDRU_API_KEY`).
- **Dockerfile:** `python:3.11-slim`, `apt-get ffmpeg libsndfile1`, `pip install -r requirements.txt`, pre-download Whisper, `uvicorn app.main:app --host 0.0.0.0 --port 7860`.
- **Frontend:** локальный запуск; при необходимости деплой — не Vercel, обсуждается отдельно.

---

## 11. Риски и решения

| Риск | Решение |
|------|---------|
| `base_url`/имя модели Cloud.ru не подтверждены | Вынести в `.env`, верифицировать на машине при подключении ключа; код уже готов через OpenAI SDK |
| Whisper медленный на CPU (small ~5–8с/ответ) | Лоадер в UI; fallback `whisper-base`/`tiny` + `language="ru"` |
| HF Spaces cold start / потеря in-memory сессий | MVP: in-memory + заметка перейти на SQLite/Redis |
| LLM «плывёт» по JSON | Pydantic-валидация + retry, строгая схема |
| RAG фейки в бою | gating по `ENVIRONMENT`; демо только в dev; реальный корпус |
| CORS | `ALLOWED_ORIGINS=http://localhost:3000` |

---

## 12. Дорожная карта (этапы, без деплоя)

1. **Этап 1 — Каркас бэкенда:** FastAPI, конфиг, lifespan, `/api/transcribe` (Whisper+ffmpeg), `/api/analyze` (заглушка), контракты.
2. **Этап 2 — DeepSeek (Cloud.ru):** `llm.py`, промпт-психолог, строгий JSON, retry.
3. **Этап 3 — RAG:** корпус (реальные факты + demo-флаги), поиск, подача контекста, gating по env.
4. **Этап 4 — Фронтенд:** Next.js, каркас страниц, запись, транскрипция на лету, раунды.
5. **Этап 5 — Дизайн по SKILL:** палитра, типографика, mood-radar, SOS-виджет, визуальная полировка.
6. **Этап 6 — Аудит источников RAG:** ✅ ВЫПОЛНЕН — 15 реальных записей Макаренко (public domain) + стемминг поиска + проверка gating и живого DeepSeek.
7. **Этап 7 — Интеграция и тест:** ✅ ВЫПОЛНЕН — боевой прогон с микрофоном: транскрипция, раунды, отчёт+сказка, скачивание MD.
8. **Этап 8 (позже) — HF Spaces деплой.**

---
*NurtureAI — SPEC, объединяющий plan.md + checklist-agent-architecture.md + SKILL.md + Promt my.txt.*
