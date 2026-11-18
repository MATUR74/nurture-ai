# -*- coding: utf-8 -*-
"""RAG-слой: разбор тем, лексический поиск, форматирование контекста.

Отдельно проверяется gating demo-фрагментов: в production в контекст
не должны попадать демонстрационные записи.
"""
from app import config, rag
from app.routers.analyze import _extract_topics


def test_knowledge_base_loads_and_validates():
    items = rag.load_items()

    assert len(items) >= 10, "корпус не должен быть пустым"
    assert all(item.id and item.text and item.source for item in items)
    assert len({item.id for item in items}) == len(items), "id должны быть уникальны"


def test_demo_items_are_visible_in_development():
    items = rag.load_items()

    assert any(item.is_demo for item in items), "в development demo-фрагменты нужны для smoke-прогона"


def test_demo_items_are_hidden_in_production(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    config.get_settings.cache_clear()
    rag.load_items.cache_clear()
    try:
        items = rag.load_items()
        assert items, "реальный корпус должен остаться"
        assert not any(item.is_demo for item in items)
    finally:
        config.get_settings.cache_clear()
        rag.load_items.cache_clear()


def test_extract_topics_from_gadgets_and_tantrums():
    topics = _extract_topics("Сын много сидит в телефоне и капризничает")

    assert "гаджет" in topics
    assert "истерик" in topics


def test_extract_topics_is_empty_for_neutral_text():
    assert _extract_topics("да") == []


def test_search_finds_tantrum_fragments():
    items = rag.search(["истерик", "истерика"], top_k=3)

    assert items, "по теме истерик корпус должен что-то находить"
    assert len(items) <= 3
    assert any("истер" in item.text.lower() for item in items)


def test_search_without_keywords_returns_nothing():
    assert rag.search([]) == []
    assert rag.search([""]) == []


def test_search_respects_top_k():
    items = rag.search(["ребёнок", "ребенок", "родител"], top_k=1)

    assert len(items) <= 1


def test_format_context_keeps_source():
    items = rag.search(["истерик"], top_k=2)

    context = rag.format_context(items)

    assert context
    for item in items:
        assert item.source in context
        assert item.text in context
