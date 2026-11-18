# -*- coding: utf-8 -*-
"""Общие фикстуры.

Тесты работают без сети и без ML-моделей: LLM подменяется моком,
Whisper не вызывается (все ветки /api/transcribe, которые проверяются,
отваливаются до обращения к модели).
"""
import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app


@pytest.fixture(autouse=True)
def deterministic_env(monkeypatch):
    """Фиксируем ENVIRONMENT=development.

    Иначе результат зависит от локального .env (у автора там production),
    а поведение RAG различается: в production demo-фрагменты выпадают.
    """
    monkeypatch.setenv("ENVIRONMENT", "development")
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


@pytest.fixture(scope="session")
def client() -> TestClient:
    """HTTP-клиент без запуска lifespan.

    `with TestClient(app)` прогревает Whisper — в CI это скачивание модели
    и минуты ожидания, а для контрактных тестов модель не нужна.
    """
    return TestClient(app)
