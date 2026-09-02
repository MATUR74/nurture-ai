"""In-memory хранилище сессий (MVP).

В production рекомендуется заменить на SQLite/Redis — сессия не теряется при
рестарте и не зависит от cold-start Hugging Face Spaces.
"""
import uuid
import threading
from typing import Optional

from app.schemas import QAPair


class Session:
    def __init__(self, session_id: str):
        self.id = session_id
        self.history: list[QAPair] = []
        self.current_round: int = 1
        self.parent_mood: str = "calm"
        self.final_markdown: Optional[str] = None
        self.fairy_tale: Optional[str] = None


class SessionManager:
    def __init__(self):
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    def create(self) -> Session:
        with self._lock:
            sid = uuid.uuid4().hex
            session = Session(sid)
            self._sessions[sid] = session
            return session

    def get(self, session_id: str) -> Optional[Session]:
        with self._lock:
            return self._sessions.get(session_id)

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)


sessions = SessionManager()
