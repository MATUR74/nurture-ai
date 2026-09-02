"""Pydantic-модели: API-контракты и схема ответа LLM."""
from typing import Literal, Optional
from pydantic import BaseModel, Field

# ==== /api/analyze ====
class QAPair(BaseModel):
    question: str
    answer: str


class AnalyzeRequest(BaseModel):
    round: int = Field(ge=1, le=3)
    history: list[QAPair] = Field(default_factory=list)


# Схема ответа LLM (раунд < 3)
class LLMQuestions(BaseModel):
    questions: list[str] = Field(min_length=1, max_length=3)
    parent_mood: str = "calm"

    def normalized_mood(self) -> str:
        return self.parent_mood.strip().lower()


# Схема ответа LLM (финал, round == 3)
class LLMFinal(BaseModel):
    final_markdown: str
    parent_mood: str = "calm"
    fairy_tale: str = ""  # сказка (также может быть включена в final_markdown)

    def normalized_mood(self) -> str:
        return self.parent_mood.strip().lower()


# Универсальный ответ для фронтенда
class AnalyzeResponse(BaseModel):
    round: int
    parent_mood: str
    questions: Optional[list[str]] = None
    final_markdown: Optional[str] = None
    fairy_tale: Optional[str] = None


# ==== /api/transcribe ====
class TranscribeResponse(BaseModel):
    text: str


# ==== RAG / корпус ====
class KnowledgeItem(BaseModel):
    id: str
    text: str
    source: str
    is_demo: bool = False
