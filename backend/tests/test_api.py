# -*- coding: utf-8 -*-
"""Контракт HTTP-слоя: /health, openapi.json, /api/analyze, /api/transcribe.

Проверяется то, что видит клиент: коды ответов, схема тела, нормализация
настроения, передача RAG-контекста в LLM и обработка сбоя LLM.
"""
import pytest

import app.routers.analyze as analyze_module
from app.schemas import LLMFinal, LLMQuestions


class RecordingLLM:
    """Мок LLM-сервиса: запоминает аргументы, возвращает заданный результат."""

    def __init__(self, result, error=None):
        self.result = result
        self.error = error
        self.calls = []

    async def analyze(self, history_pairs, rag_context, final):
        self.calls.append(
            {"history": history_pairs, "rag_context": rag_context, "final": final}
        )
        if self.error is not None:
            raise self.error
        return self.result


def _questions(**over):
    payload = {"questions": ["Вопрос 1?", "Вопрос 2?", "Вопрос 3?"], "parent_mood": "calm"}
    payload.update(over)
    return LLMQuestions(**payload)


def _final(**over):
    payload = {
        "final_markdown": "# Отчёт\n\n## Профиль\nтекст",
        "parent_mood": "calm",
        "fairy_tale": "Жил-был зайчик...",
    }
    payload.update(over)
    return LLMFinal(**payload)


def _ask(client, round_=2, answers=None):
    if answers is None:
        answers = ["Сын много сидит в телефоне и капризничает"]
    return client.post(
        "/api/analyze",
        json={
            "round": round_,
            "history": [{"question": "Как дела?", "answer": a} for a in answers],
        },
    )


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_openapi_lists_public_endpoints(client):
    r = client.get("/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert "/api/analyze" in paths
    assert "/api/transcribe" in paths


def test_mid_round_returns_questions(client, monkeypatch):
    llm = RecordingLLM(_questions())
    monkeypatch.setattr(analyze_module, "llm_service", llm)

    r = _ask(client, round_=2)

    assert r.status_code == 200
    body = r.json()
    assert body["round"] == 2
    assert body["questions"] == ["Вопрос 1?", "Вопрос 2?", "Вопрос 3?"]
    assert body["final_markdown"] is None
    assert llm.calls[0]["final"] is False


def test_mood_is_normalised(client, monkeypatch):
    monkeypatch.setattr(
        analyze_module, "llm_service", RecordingLLM(_questions(parent_mood="  Stressed "))
    )

    r = _ask(client)

    assert r.status_code == 200
    assert r.json()["parent_mood"] == "stressed"


def test_final_round_returns_report_and_tale(client, monkeypatch):
    llm = RecordingLLM(_final())
    monkeypatch.setattr(analyze_module, "llm_service", llm)

    r = _ask(client, round_=3, answers=["текст", "текст2"])

    assert r.status_code == 200
    body = r.json()
    assert body["round"] == 3
    assert body["final_markdown"].startswith("# Отчёт")
    assert body["fairy_tale"]
    assert body["questions"] is None
    assert llm.calls[0]["final"] is True


def test_rag_context_is_passed_to_llm(client, monkeypatch):
    llm = RecordingLLM(_questions())
    monkeypatch.setattr(analyze_module, "llm_service", llm)

    _ask(client, answers=["Опять истерика из-за телефона, не оторвать от экрана"])

    rag_context = llm.calls[0]["rag_context"]
    assert rag_context, "для темы «гаджеты/истерики» контекст должен найтись в базе"
    assert "[" in rag_context, "фрагменты должны приходить с источником в квадратных скобках"


def test_rag_context_is_empty_without_topics(client, monkeypatch):
    llm = RecordingLLM(_questions())
    monkeypatch.setattr(analyze_module, "llm_service", llm)

    r = _ask(client, answers=["да"])

    assert r.status_code == 200
    assert llm.calls[0]["rag_context"] == ""


@pytest.mark.parametrize("round_", [0, 4, -1])
def test_round_out_of_range_is_rejected(client, monkeypatch, round_):
    monkeypatch.setattr(analyze_module, "llm_service", RecordingLLM(_questions()))

    r = _ask(client, round_=round_)

    assert r.status_code == 422


def test_llm_failure_becomes_502(client, monkeypatch):
    monkeypatch.setattr(
        analyze_module, "llm_service", RecordingLLM(_questions(), error=RuntimeError("timeout"))
    )

    r = _ask(client)

    assert r.status_code == 502
    assert "Ошибка LLM" in r.json()["detail"]


def test_transcribe_rejects_empty_file(client):
    r = client.post("/api/transcribe", files={"audio_file": ("a.webm", b"", "audio/webm")})

    assert r.status_code == 400


def test_transcribe_rejects_oversized_file(client):
    # Лимит по умолчанию — 120 c * 32 000 байт/с
    payload = b"\x00" * (120 * 32_000 + 1)
    r = client.post("/api/transcribe", files={"audio_file": ("a.webm", payload, "audio/webm")})

    assert r.status_code == 413
