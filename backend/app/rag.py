"""База знаний (RAG): реальные факты + изолированный demo-корпус.

Правило (согласовано): боевая эксплуатация работает ТОЛЬКО на реальных источниках.
Demo-записи (is_demo=true) загружаются только в development и служат smoke-тестами.
"""
import json
import os
from functools import lru_cache
from typing import Iterable

from app.config import get_settings
from app.schemas import KnowledgeItem

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
KB_PATH = os.path.join(DATA_DIR, "knowledge_base.json")


@lru_cache(maxsize=1)
def load_items() -> list[KnowledgeItem]:
    settings = get_settings()
    if not os.path.exists(KB_PATH):
        return []
    with open(KB_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)
    items = raw if isinstance(raw, list) else raw.get("entries", [])
    items = [KnowledgeItem.model_validate(i) for i in items]
    if settings.is_production:
        # В production demo-записи НЕ попадают в контекст
        items = [i for i in items if not i.is_demo]
    return items


def _normalize(s: str) -> str:
    return s.lower().strip().replace("ё", "е")


def _stem(word: str) -> str:
    """Лёгкий русский стемминг: обрезает окончания, чтобы «капризничает»
    совпало с «капризов», «истерики» с «истерика» и т.п. Без внешних библиотек."""
    w = _normalize(word)
    # убираем пунктуацию
    w = "".join(ch for ch in w if ch.isalnum())
    suffixes = [
        "иями", "ями", "ами", "ого", "его", "ому", "ему", "ыми", "ими",
        "ах", "ях", "ий", "ый", "ой", "ая", "яя", "ое", "ее", "ые", "ие",
        "ам", "ям", "ов", "ев", "ей", "у", "ю", "а", "я", "о", "е", "ы", "и",
        "ь",
    ]
    for suf in suffixes:
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _variants(kw: str) -> list[str]:
    """Варианты ключа: вся фраза целиком + стемы отдельных слов (для фраз — первое слово тоже)."""
    kw_norm = _normalize(kw)
    variants = [kw_norm]
    words = [w for w in kw_norm.split() if len(w) > 3]
    for w in words:
        st = _stem(w)
        if len(st) >= 4 and st not in variants:
            variants.append(st)
    return variants


def _score(item: KnowledgeItem, keywords: Iterable[str]) -> int:
    text_norm = _normalize(item.text)
    text_stems = {_stem(w) for w in text_norm.split()}
    score = 0
    for kw in keywords:
        for v in _variants(kw):
            if not v:
                continue
            if v in text_norm:
                score += 2 if v == _normalize(kw) else 1
            elif v in text_stems:
                score += 1
    return score


def search(keywords: Iterable[str], top_k: int = 3) -> list[KnowledgeItem]:
    """Простой лексический поиск по корпусу (без внешних векторных зависимостей)."""
    items = load_items()
    keyword_set = [k for k in keywords if k]
    if not keyword_set:
        return []
    scored = [(item, _score(item, keyword_set)) for item in items]
    scored = [s for s in scored if s[1] > 0]
    scored.sort(key=lambda s: s[1], reverse=True)
    return [item for item, _ in scored[:top_k]]


def format_context(items: Iterable[KnowledgeItem]) -> str:
    parts = []
    for it in items:
        parts.append(f"[{it.source}] {it.text}")
    return "\n\n".join(parts)
