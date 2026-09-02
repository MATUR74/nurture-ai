"""NurtureAI Backend — FastAPI приложение."""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import analyze, transcribe

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nurtureai")


def _setup_ffmpeg_path() -> None:
    """Если задан FFMPEG_PATH, добавляем его папку в PATH.

    Нужно, чтобы и наш код, и внутренний декодер transformers (который ищет
    ffmpeg для чтения аудио-файлов) находили ffmpeg — БЕЗ установки в системный PATH.
    """
    settings = get_settings()
    if not settings.ffmpeg_path:
        return
    ffdir = os.path.dirname(settings.ffmpeg_path)
    cur = os.environ.get("PATH", "")
    if ffdir and ffdir not in cur:
        os.environ["PATH"] = ffdir + os.pathsep + cur
        logger.info("ffmpeg dir добавлен в PATH: %s", ffdir)


_setup_ffmpeg_path()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Прогреваем модель Whisper один раз при старте (лениво и без падения,
    # если зависимости тяжёлых ML-библиотек ещё не установлены).
    try:
        from app.asr import get_pipeline
        get_pipeline()
        logger.info("Whisper-модель прогрета")
    except Exception as e:  # noqa: BLE001
        logger.warning("Whisper-модель не прогрета при старте: %s", e)
    yield


settings = get_settings()
app = FastAPI(title="NurtureAI Backend", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcribe.router)
app.include_router(analyze.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
