"""Прямой живой вызов LLMService (async). Без TestClient и нарушения асинхронности."""
import asyncio
import logging
import json

logging.getLogger("httpx").setLevel(logging.ERROR)
logging.getLogger("httpcore").setLevel(logging.ERROR)
logging.getLogger("nurtureai").setLevel(logging.ERROR)

from app.llm import llm_service


async def main():
    history = [
        {"question": "Расскажите о ребенке", "answer": "Сыну 5 лет, обожает машинки и мультики, характер активный и упрямый."},
        {"question": "Главная трудность", "answer": "Он много сидит в телефоне и планшете, устраивает истерики, когда просим выключить."},
    ]
    try:
        res = await llm_service.analyze(history, rag_context="", final=False)
        print("=== ROUND 2 (вопросы) ===")
        print(json.dumps(res.model_dump(), ensure_ascii=False, indent=2))
    except Exception as e:  # noqa: BLE001
        print("ANALYZE ERROR:", type(e).__name__, e)


asyncio.run(main())