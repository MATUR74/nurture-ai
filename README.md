**English** | [Русский](README_RU.md)

# NurtureAI — Parental Peace Keeper

Parental peace keeper: a voice interview (3 rounds × 3 questions), on-the-fly Whisper transcription, empathetic analysis via DeepSeek (Cloud.ru), a final Markdown report and a therapeutic fairy tale for the child.

> Documents: `SPEC.md` — the single agreed technical specification.
>
> ⚠️ NurtureAI is a reflection tool for parents and does not replace consultation with a child psychologist or physician.

## Screenshots

### Start screen
![Landing — session start](screenshots/landing.png)

### Voice interview — on-the-fly transcription
![Question with recognized answer text](screenshots/question-transcription.png)

### The Keeper is analyzing the answers
![Between rounds: analyzing answers and preparing next questions](screenshots/thinking-state.png)

### Emotional radar and SOS widget
![Under stress the UI changes its palette and starts a breathing exercise](screenshots/mood-sos.png)

### Breathing in action
![Breathing exercise: the circle guides inhale and exhale with a countdown](screenshots/breathing-exercise.png)

### Session finale — dynamic questions
![Round 3: questions based on all previous answers and the report button](screenshots/round3-final.png)

### Final report
![Markdown report: child profile, triggers, action plan](screenshots/report.png)

### Analysis grounded in sources
![Trigger analysis referencing A.S. Makarenko and a weekly action plan](screenshots/report-triggers.png)

### A fairy tale for the child
![Therapeutic bedtime story — characters mirror the child's situation; a source citation (Makarenko, 1937) sits right above](screenshots/fairy-tale.png)

### API documentation
![Swagger — /api/transcribe and /api/analyze endpoints (OpenAPI 3.1)](screenshots/swagger-api.png)

## Stack
- **Frontend:** Next.js 15 (App Router), React 19, Tailwind. Runs locally.
- **Backend:** FastAPI (Python 3.11+), Whisper, ffmpeg.
- **LLM:** DeepSeek via Cloud.ru (OpenAI-compatible API) — `foundation-models.api.cloud.ru/v1`, model `deepseek-ai/DeepSeek-V4-Flash`.

## Quick start

### Backend (port 8000)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate         # macOS/Linux  |  Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # macOS/Linux  |  Windows: copy .env.example .env
                                  # then fill in CLOUDRU_API_KEY in .env
uvicorn app.main:app --reload --port 8000
```

> ⚠️ **ffmpeg** must be in PATH for transcription (or set `FFMPEG_PATH` in `.env`).
> Without it `/api/transcribe` will return an error.
> Running Whisper needs heavy ML dependencies — see `requirements.txt`
> (torch, transformers). The lightweight smoke test runs without them.

### Frontend (port 3000)
```bash
cd frontend
npm install
cp .env.local.example .env.local  # macOS/Linux  |  Windows: copy .env.local.example .env.local
                                  # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Open http://localhost:3000.

## Endpoints
- `GET /health` — health check.
- `POST /api/transcribe` — audio (webm) → text (Whisper + ffmpeg).
- `POST /api/analyze` — answer history → 3 questions or the final report (+ fairy tale, parent_mood).

## Knowledge base (RAG)
`backend/data/knowledge_base.json`. Records with `is_demo: true` are loaded **only
in development** (`ENVIRONMENT=development`). In production they are excluded —
only the real corpus of sources works (to be extended, see Stage 6 in SPEC).

## Security
- **CORS** restricted via `ALLOWED_ORIGINS` (defaults to `http://localhost:3000` only).
- **Prompt-injection guard**: parent's answers (untrusted voice input) are explicitly
  marked as untrusted data in system prompts; the LLM is instructed not to follow
  embedded commands, not to reveal the system prompt and not to change the response format.
- **Secrets** live only in `.env` (not committed) — see `.env.example`.
- **Audio size limit** (`413`) against abuse; **retry with a self-correcting
  prompt** for LLM calls.

## Tests
```bash
cd backend
.venv/bin/python smoke_test.py    # macOS/Linux  |  Windows: .venv\Scripts\python smoke_test.py
                                  # /api/analyze contract test (mock LLM, no network)
```
