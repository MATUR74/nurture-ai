"""Прямой живой вызов финального раунда DeepSeek (отчёт + сказка)."""
import asyncio
import json
import logging
import sys

logging.getLogger("httpx").setLevel(logging.ERROR)
logging.getLogger("httpcore").setLevel(logging.ERROR)
logging.getLogger("nurtureai").setLevel(logging.ERROR)

sys.stdout.reconfigure(encoding="utf-8")

from app.llm import llm_service


async def main():
    history = [
        {"question": "q1", "answer": "Сыну 5 лет, активный и упрямый."},
        {"question": "q2", "answer": "Много сидит в телефоне, истерики при отключении."},
        {"question": "q3", "answer": "Люблю читать ему перед сном."},
        {"question": "q4", "answer": "Истерики чаще вечером, когда устал."},
        {"question": "q5", "answer": "Пробовали таймеры, но требует ещё."},
        {"question": "q6", "answer": "Хочу, чтобы больше играл на улице."},
    ]
    try:
        res = await llm_service.analyze(history, rag_context="", final=True)
        print("=== FINAL ===")
        print("parent_mood:", res.parent_mood)
        print("fairy_tale (первые 200):", (res.fairy_tale or "")[:200])
        print("final_markdown длина:", len(res.final_markdown or ""))
        md = res.final_markdown or ""
        print("\n--- MARKDOWN (первые 1000) ---")
        print(md[:1000])
    except Exception as e:  # noqa: BLE001
        print("ERROR:", type(e).__name__, str(e)[:400])


asyncio.run(main())