# Hugging Face Spaces — Docker SDK.
# Backend: FastAPI + Whisper (транскрибация) + DeepSeek (Cloud.ru).
FROM python:3.11-slim

WORKDIR /app

# ffmpeg ОБЯЗАТЕЛЕН для конвертации webm -> wav (Whisper не читает webm).
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Зависимости Python
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Предзагрузка Whisper при сборке (быстрый холодный старт Space)
RUN python -c "from transformers import pipeline; pipeline('automatic-speech-recognition', model='openai/whisper-small', device='cpu')"

# Код приложения
COPY app ./app
COPY data ./data

# Hugging Face Spaces слушает порт 7860
EXPOSE 7860

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]