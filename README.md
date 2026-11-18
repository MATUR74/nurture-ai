**English** | [Русский](README_RU.md)

# NurtureAI — Parental Peace Keeper

[![backend-tests](https://github.com/MATUR74/nurture-ai/actions/workflows/backend-tests.yml/badge.svg)](https://github.com/MATUR74/nurture-ai/actions/workflows/backend-tests.yml)

Parental peace keeper: a voice interview (3 rounds × 3 questions), on-the-fly Whisper transcription, empathetic analysis via DeepSeek (Cloud.ru), a final Markdown report and a therapeutic fairy tale for the child.

> Documents: `SPEC.md` — the single agreed technical specification.
>
> ⚠️ NurtureAI is a reflection tool for parents and does not replace consultation with a child psychologist or physician.

## Screenshots

> Demo screenshots show a fictional scenario. Real sessions stay local and are never published.

### Start screen
![Landing — session start](screenshots/landing.png)

### Voice interview in action
![Voice flow: question → recording → recognized answer → next question](screenshots/demo-voice.gif)

### The Keeper is analyzing the answers
![Between rounds: analyzing answers and preparing next questions](screenshots/thinking-state.png)

### Emotional radar and SOS widget
![Under stress the UI changes its palette and starts a breathing exercise](screenshots/mood-sos.png)

### Breathing in action
![Breathing exercise: the circle guides inhale and exhale with a countdown](screenshots/breathing-exercise.png)

### Voice interview — questions built from previous answers
![Round 3: follow-up questions based on what the parent said earlier, with recognized answers](screenshots/demo-interview.png)

### Final report — profile, triggers and a weekly plan
![Markdown report: child profile, recurring triggers, strengths and a plan for the week](screenshots/demo-report.png)

### Bedtime story
![Therapeutic bedtime story about a hedgehog whose tower keeps falling down](screenshots/demo-fairy-tale.png)

### Final report — structure
The session ends with a Markdown report:

- child profile and situation summary;
- recurring triggers mapped to the parent's answers;
- a weekly action plan built from those triggers;
- a therapeutic bedtime story with cited sources.

> Screenshots of a real report are intentionally not published: they contain a parent's personal answers. The app runs locally and the report stays on the user's machine.

### API documentation
![Swagger — /api/transcribe and /api/analyze endpoints (OpenAPI 3.1)](screenshots/swagger-api.png)

## Stack
- **Frontend:** Next.js 15 (App Router), React 19, Tailwind. Runs locally.
- **Backend:** FastAPI (Python 3.11+), Whisper, ffmpeg.
- **LLM:** DeepSeek via Cloud.ru (OpenAI-compatible API) — `foundation-models.api.cloud.ru/v1`, model `deepseek-ai/DeepSeek-V4-Flash`.

## RU infrastructure

The LLM runs on **Cloud.ru Foundation Models** (DeepSeek-V4-Flash), and Whisper runs **locally on CPU** — the parent's audio never leaves the machine. The rest is Docker + FastAPI + Next.js and runs on any VPS; the RAG index is in-process, with no external vector database.

Status: **designed, not deployed** — the LLM layer is already on a Russian provider. Details: [`docs/ru-substitution.md`](https://github.com/MATUR74/ai-agent-infrastructure/blob/master/docs/ru-substitution.md).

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
> (torch, transformers). The test suite runs without them: Whisper is never called.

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
only the real corpus of sources works (to be extended, see Stage 6 in [SPEC.md](SPEC.md)).

## Architecture Decisions

### Why lexical retrieval instead of a vector database?

The knowledge base is a small curated corpus (`backend/data/knowledge_base.json`), not an
open document dump. That changes the trade-off:

- **Predictable results on a small corpus.** With a few dozen curated fragments and a
  stable vocabulary, stemming plus `top_k=3` returns what a human would pick. Embeddings
  add recall that this corpus does not need.
- **No external dependencies.** No Pinecone/Weaviate, no embedding model, no index to keep
  in sync with the data. Install the requirements and retrieval works.
- **No network round-trip.** Retrieval runs in-process — one less component that can fail
  between the parent's answer and the report.
- **Deterministic debugging.** The same answer returns the same fragments, so a wrong
  citation is visible in the retrieval output instead of hidden inside a similarity score.

The cost: this does not scale to thousands of unstructured documents. Past a few hundred
fragments the decision should be revisited — that is the condition, not a disclaimer.

### Why Whisper runs locally on CPU

A parent's voice is the most sensitive data in this product. Cloud transcription would
mean sending family conversations to a third party and paying per minute for it. Local
Whisper keeps the audio on the machine and costs only latency; the trade-off is accuracy
and speed, which is acceptable for short answers.

## Security
- **CORS** restricted via `ALLOWED_ORIGINS` (defaults to `http://localhost:3000` only).
- **Prompt-injection guard**: parent's answers (untrusted voice input) are explicitly
  marked as untrusted data in system prompts; the LLM is instructed not to follow
  embedded commands, not to reveal the system prompt and not to change the response format.
  The guard itself is `GUARD_INJECTION` in [`backend/app/llm.py`](backend/app/llm.py).
- **Secrets** live only in `.env` (not committed) — see `.env.example`.
- **Audio size limit** (`413`) against abuse; **retry with a self-correcting
  prompt** for LLM calls.

## Tests

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

22 tests, no network and no model download: the LLM is mocked, Whisper is not called.

- `/api/analyze` — both branches (questions / final report), mood normalisation,
  RAG context actually reaching the LLM, `422` on an invalid round, `502` on an LLM failure.
- `/api/transcribe` — guards before the model is touched: `400` on empty audio, `413` over the limit.
- `openapi.json` and `/health` — contract stays in place.
- RAG layer — topic extraction, lexical search, and the production gating of demo fragments.

CI runs the same suite on every push that touches `backend/`:
[`.github/workflows/backend-tests.yml`](.github/workflows/backend-tests.yml).

## License

MIT — see [LICENSE](LICENSE).
