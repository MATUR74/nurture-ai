"""Конфигурация приложения (pydantic-settings).

Приоритет: переменные окружения (например, секреты Hugging Face Spaces)
затем значения из .env-файла (если он есть). Файл необязателен — в HF его нет.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        # env_var имеет приоритет над .env; отсутствие .env не ошибка
    )

    # Cloud.ru / DeepSeek
    cloudru_api_key: str = ""
    # Актуальный endpoint Cloud.ru AI Foundry (OpenAI-совместимый).
    cloudru_base_url: str = "https://foundation-models.api.cloud.ru/v1"
    llm_model: str = "deepseek-ai/DeepSeek-V4-Flash"

    # Whisper
    whisper_model: str = "openai/whisper-small"

    # Режим: development | production (gating demo-корпус RAG)
    environment: str = "development"

    # Приложение
    max_audio_duration_seconds: int = 120
    allowed_origins: str = "http://localhost:3000"
    # Путь к ffmpeg.exe (локально, напр. portable на D:). Если пусто — ищем в PATH.
    ffmpeg_path: str = ""

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
