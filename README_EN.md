# NurtureAI — Parental Peace Keeper

Parental peace keeper: a voice interview (3 rounds × 3 questions), on-the-fly Whisper
transcription, empathetic analysis via DeepSeek (Cloud.ru), a final Markdown report
and a therapeutic fairy tale for the child.

> Documents: `SPEC.md` — the single agreed technical specification.
>
> ⚠️ NurtureAI is a reflection tool for parents and does not replace consultation with a child psychologist or physician.

## Stack
- **Frontend:** Next.js 15 (App Router), React 19, Tailwind. Runs locally.
- **Backend:** FastAPI (Python 3.11+), Whisper, ffmpeg.
- **LLM:** DeepSeek via Cloud.ru (OpenAI-compatible API) — `foundation-models.api.cloud.ru/v1`, model `deepseek-ai/DeepSeek-V4-Flash`.

## Quick Start

### Backend (port 8000)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Windows  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # Windows  |  macOS/Linux: cp .env.example .env
                                    # then fill in CLOUDRU_API_KEY in .env
uvicorn app.main:app --reload --port 8000
```

> ⚠️ **ffmpeg** must be available (in PATH or via `FFMPEG_PATH` in `.env`) for transcription.
> Without it, `/api/transcribe` returns an error. Whisper (heavy ML libraries) requires the
> full dependencies in `requirements.txt` (torch, transformers). In the light smoke test the
> server starts without them.

### Frontend (port 3000)
```bash
cd frontend
npm install
copy .env.local.example .env.local  # Windows  |  macOS/Linux: cp .env.local.example .env.local
                                    # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Open http://localhost:3000.

## Endpoints
- `GET /health` — health check.
- `POST /api/transcribe` — audio (webm) → text (Whisper + ffmpeg).
- `POST /api/analyze` — answer history → 3 questions or a final report (+ fairy tale, parent_mood).

## Knowledge Base (RAG)
`backend/data/knowledge_base.json`. Entries with `is_demo: true` are loaded **only in
development** (`ENVIRONMENT=development`). In production they are excluded — only the real
source corpus is used (to be expanded, see Stage 6 in SPEC).

## Security
- **CORS** restricted via `ALLOWED_ORIGINS` (default: `http://localhost:3000` only).
- **Prompt-injection guard**: parent answers (untrusted voice input) are explicitly marked
  as untrusted data in the system prompts; the LLM is instructed to never follow embedded
  instructions, reveal the system prompt, or change the response format.
- **Secrets** live only in `.env` (not committed) — see `.env.example`.
- **Audio size limit** (`413`) to prevent abuse; **retry with self-correcting prompt** for LLM calls.

## Tests
```bash
cd backend
.venv\Scripts\python smoke_test.py   # Windows  |  macOS/Linux: .venv/bin/python smoke_test.py
                                    # /api/analyze contract (mocked LLM, no network)
```