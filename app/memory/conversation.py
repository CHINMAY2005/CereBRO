"""
Session-aware conversation memory.
Each instance manages one chat session with a UUID and an auto-generated title.
"""
from app.config import MAX_HISTORY_TURNS
from app.logger import get_logger
from app.memory.models import Message
from app.memory.storage import (
    new_session_id, save_session, load_session, _make_title
)

log = get_logger("memory")


class ConversationMemory:
    def __init__(self, system_prompt: str = "", session_id: str | None = None):
        self._system_prompt = system_prompt
        self._title: str = "New Chat"
        self._attached_document: str | None = None

        if session_id:
            # Load an existing session
            data = load_session(session_id)
            if data:
                self._session_id = session_id
                self._title = data.get("title", "New Chat")
                self._attached_document = data.get("attached_document")
                self._history: list[Message] = data["messages"]
                self._trim()
                return

        # Fresh session
        self._session_id = new_session_id()
        self._history: list[Message] = []

    # ── Properties ───────────────────────────────────────────────────────────
    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def title(self) -> str:
        return self._title
        
    @property
    def attached_document(self) -> str | None:
        return self._attached_document
        
    @attached_document.setter
    def attached_document(self, val: str | None):
        self._attached_document = val
        self._save()

    # ── Mutators ─────────────────────────────────────────────────────────────
    def add_user(self, text: str) -> None:
        # Auto-generate title from the very first user message
        if not self._history:
            self._title = _make_title(text)
        self._history.append(Message(role="user", content=text))
        self._trim()
        self._save()

    def add_assistant(self, text: str) -> None:
        self._history.append(Message(role="assistant", content=text))
        self._trim()
        self._save()

    def clear(self) -> None:
        """Reset to a brand-new session (does NOT delete the old file)."""
        self._session_id = new_session_id()
        self._title = "New Chat"
        self._attached_document = None
        self._history.clear()
        log.info("Conversation memory cleared; new session %s", self._session_id)

    # ── Accessors ─────────────────────────────────────────────────────────────
    def to_ollama_messages(self) -> list[dict]:
        msgs = []
        if self._system_prompt:
            msgs.append({"role": "system", "content": self._system_prompt})
        for m in self._history:
            msgs.append({"role": m.role, "content": m.content})
        return msgs

    @property
    def last_user_message(self) -> str:
        for m in reversed(self._history):
            if m.role == "user":
                return m.content
        return ""

    def __len__(self) -> int:
        return len(self._history)

    # ── Private ───────────────────────────────────────────────────────────────
    def _trim(self) -> None:
        max_items = MAX_HISTORY_TURNS * 2
        if len(self._history) <= max_items:
            return
        # Preserve oldest messages as a summary sentinel so context isn't lost silently
        overflow = self._history[:-max_items]
        summary_parts = [f"{m.role}: {m.content[:120]}" for m in overflow]
        summary = "…[Earlier conversation summary: " + " | ".join(summary_parts[:6]) + "]"
        # Keep summary as a system-level user message at the top, then truncate
        from app.memory.models import Message
        summary_msg = Message(role="user", content=summary)
        self._history = [summary_msg] + self._history[-max_items:]

    def _save(self) -> None:
        """Persist the current session to disk only if there's content."""
        if self._history or self._attached_document:
            save_session(self._session_id, self._title, self._history, self._attached_document)
