"""Распознавание речи: Whisper + ffmpeg (webm/ogg -> wav 16kHz mono)."""
import os
import shutil
import subprocess
import tempfile
from functools import lru_cache

from app.config import get_settings


@lru_cache(maxsize=1)
def get_pipeline():
    """Загружаем модель один раз при старте приложения."""
    from transformers import pipeline
    settings = get_settings()
    return pipeline(
        "automatic-speech-recognition",
        model=settings.whisper_model,
        device="cpu",
        chunk_length_s=30,
    )


def _ffmpeg_bin() -> str:
    """Возвращает путь к ffmpeg: из env FFMPEG_PATH или из PATH."""
    settings = get_settings()
    if getattr(settings, "ffmpeg_path", ""):
        return settings.ffmpeg_path
    # fallback: ищем в PATH
    found = shutil.which("ffmpeg")
    return found or "ffmpeg"


def _ffmpeg_available() -> bool:
    if getattr(get_settings(), "ffmpeg_path", ""):
        return os.path.exists(get_settings().ffmpeg_path)
    return shutil.which("ffmpeg") is not None


def _convert_to_wav(webm_path: str) -> str:
    """Конвертация webm -> wav (16kHz, mono) через ffmpeg. Возвращает путь к wav."""
    if not _ffmpeg_available():
        raise RuntimeError(
            'ffmpeg не найден. Укажите FFMPEG_PATH (путь к ffmpeg.exe) в .env или добавьте ffmpeg в PATH.'
        )
    wav_path = webm_path.rsplit(".", 1)[0] + ".wav"
    proc = subprocess.run(
        [
            _ffmpeg_bin(), "-y", "-i", webm_path,
            "-ar", "16000",
            "-ac", "1",
            "-f", "wav",
            wav_path,
        ],
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {proc.stderr.decode(errors='ignore')}")
    return wav_path


async def transcribe_audio(audio_bytes: bytes, original_ext: str = ".webm") -> str:
    """Транскрибирует аудио-байты. Обрабатывает конвертацию и чистку temp."""
    tmp_webm = None
    tmp_wav = None
    try:
        # 1. Сохраняем исходный аудио во временный файл
        with tempfile.NamedTemporaryFile(suffix=original_ext, delete=False) as f:
            f.write(audio_bytes)
            tmp_webm = f.name

        # 2. Если это webm/ogg — конвертируем в wav (Whisper не читает webm напрямую)
        lower_ext = original_ext.lower()
        if lower_ext in (".webm", ".ogg", ".mp4", ".m4a"):
            tmp_wav = _convert_to_wav(tmp_webm)
        else:
            tmp_wav = tmp_webm

        # 3. Транскрибация через pipeline (передаём путь — самый надёжный способ)
        script = get_pipeline()
        result = script(
            tmp_wav,
            generate_kwargs={"language": "ru", "task": "transcribe"},
        )
        return result["text"].strip()
    finally:
        for path in (tmp_webm, tmp_wav):
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass
