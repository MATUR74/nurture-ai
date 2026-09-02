"""POST /api/analyze — анализ ответов через DeepSeek (+ RAG контекст)."""
import re
from fastapi import APIRouter, HTTPException

from app.llm import llm_service
from app.rag import format_context, search
from app.schemas import AnalyzeRequest, AnalyzeResponse, QAPair

router = APIRouter(prefix="/api", tags=["analyze"])

# Словарь для лексического поиска в базе знаний
TOPIC_KEYWORDS = {
    "гаджет": ["гаджет", "телефон", "планшет", "экран", "телевизор", "мультик", "играет"],
    "истерик": ["истерик", "каприз", "крик", "плач", "злится", "гнев"],
    "учёб": ["учиться", "школ", "домашн", "урок", "учёб", "оценк", "нежелание"],
    "сон": ["сон", "спать", "засыпа", "страшн", "ноч"],
    "эмоци": ["эмоци", "чувств", "страх", "тревог", "пережив", "обид"],
    "еда": ["есть", "еда", "куш", "аппетит", "отказ"],
}


def _extract_topics(text: str) -> list[str]:
    """Определяем темы из ответов родителя для поиска по базе знаний."""
    text_low = text.lower()
    found = []
    for key, words in TOPIC_KEYWORDS.items():
        if any(w in text_low for w in words):
            found.append(key)
    return found


def _build_rag_context(history: list[QAPair]) -> str:
    answers_text = " ".join(p.answer for p in history)
    topics = _extract_topics(answers_text)

    keywords: list[str] = []
    if topics:
        # Все синонимы совпавших тем
        for t in topics:
            keywords.extend(TOPIC_KEYWORDS.get(t, []))
    # плюс значимые слова из ответов (fallback и точность)
    keywords += [w for w in re.findall(r"[а-яё]{4,}", answers_text.lower()) if w]

    # ищем по уникальным ключам (без шумовых коротких)
    unique = list(dict.fromkeys(k for k in keywords if len(k) >= 4))
    if not unique:
        return ""
    items = search(unique, top_k=3)
    return format_context(items) if items else ""


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    if req.round < 1 or req.round > 3:
        raise HTTPException(status_code=400, detail="round должен быть от 1 до 3")

    history_pairs = [{"question": p.question, "answer": p.answer} for p in req.history]
    rag_context = _build_rag_context(req.history)
    final = req.round >= 3

    try:
        result = await llm_service.analyze(history_pairs, rag_context, final=final)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Ошибка LLM: {e}")

    return AnalyzeResponse(
        round=req.round,
        parent_mood=result.normalized_mood(),
        questions=getattr(result, "questions", None),
        final_markdown=getattr(result, "final_markdown", None),
        fairy_tale=getattr(result, "fairy_tale", None),
    )
