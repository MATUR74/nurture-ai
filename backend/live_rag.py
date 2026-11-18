# -*- coding: utf-8 -*-
"""Живой тест RAG: round=3 через реальный /api/analyze с ответами про крик/дисциплину."""
import json
import urllib.request

body = {
    "round": 3,
    "history": [
        {"question": "Расскажите о ребёнке", "answer": "Он часто не слушается, я кричу на него и иногда наказываю, он боится"},
        {"question": "Как вы справляетесь", "answer": "Стараюсь требовать послушание, но нет режима и дисциплины"},
        {"question": "Что пробовали", "answer": "Пробовал разговаривать, но мало общаемся, он больше играет сам"},
    ],
}
req = urllib.request.Request(
    "http://127.0.0.1:8000/api/analyze",
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json; charset=utf-8"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=180) as r:
    resp = json.loads(r.read().decode("utf-8"))
open("rag_live.json", "w", encoding="utf-8").write(json.dumps(resp, ensure_ascii=False, indent=2))
rep = resp.get("report", "")
print("MOOD:", resp.get("parent_mood"))
print("REPORT_LEN:", len(rep))
print("HAS_SOURCE:", "Макаренко" in rep)
print("HAS_STARS:", "**" in rep or "##" in rep)
