"""POST /api/transcribe — транскрибация аудио через Whisper."""
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.asr import transcribe_audio
from app.config import get_settings
from app.schemas import TranscribeResponse

router = APIRouter(prefix="/api", tags=["transcribe"])


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(audio_file: UploadFile = File(...)) -> TranscribeResponse:
    settings = get_settings()
    data = await audio_file.read()

    if not data:
        raise HTTPException(status_code=400, detail="Пустой аудиофайл")

    # Простое ограничение длительности/размера (защита от злоупотреблений)
    if settings.max_audio_duration_seconds > 0 and len(data) > settings.max_audio_duration_seconds * 32_000:
        raise HTTPException(status_code=413, detail="Аудиофайл слишком большой")

    # Определяем расширение по имени/типу файла
    name = (audio_file.filename or "audio.webm").lower()
    ext = ".webm"
    for known in (".webm", ".ogg", ".wav", ".mp3", ".m4a", ".mp4"):
        if name.endswith(known):
            ext = known
            break

    try:
        text = await transcribe_audio(data, ext)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(e))

    return TranscribeResponse(text=text)
