"""Smoke-тест контракта /api/analyze с замоканным LLM (без сети)."""
import json
from fastapi.testclient import TestClient
from app.main import app
from app.routers import analyze
from app.schemas import LLMQuestions, LLMFinal


class MockQuestionsService:
    async def analyze(self, history_pairs, rag_context, final):
        return LLMQuestions(
            questions=["Вопрос 1?", "Вопрос 2?", "Вопрос 3?"],
            parent_mood="stressed",
        )


class MockFinalService:
    async def analyze(self, history_pairs, rag_context, final):
        return LLMFinal(
            final_markdown="# Отчёт\n\n## Профиль\nтекст",
            parent_mood="calm",
            fairy_tale="Жил-был зайчик...",
        )


def run():
    c = TestClient(app)

    # Раунд < 3 — подменяем сервис ВНУТРИ модуля analyze
    analyze.llm_service = MockQuestionsService()
    r = c.post(
        "/api/analyze",
        json={
            "round": 2,
            "history": [
                {"question": "q", "answer": "Сын много сидит в телефоне и капризничает"}
            ],
        },
    )
    print("round<3:", r.status_code)
    print(json.dumps(r.json(), ensure_ascii=False))
    assert r.status_code == 200
    assert len(r.json()["questions"]) == 3
    assert r.json()["parent_mood"] == "stressed"

    # Финал
    analyze.llm_service = MockFinalService()
    r = c.post(
        "/api/analyze",
        json={
            "round": 3,
            "history": [
                {"question": "q", "answer": "текст"},
                {"question": "q2", "answer": "текст2"},
            ],
        },
    )
    print("final:", r.status_code)
    body = r.json()
    keep = {k: body[k] for k in ("round", "parent_mood", "fairy_tale", "questions", "final_markdown")}
    print(json.dumps(keep, ensure_ascii=False))
    assert r.status_code == 200
    assert body["final_markdown"]
    assert body["fairy_tale"]
    print("OK")


if __name__ == "__main__":
    run()