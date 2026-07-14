"""
Chat session storage — ChatGPT-style.
Each conversation is saved as its own JSON file in chat_sessions/.
Files are named by session UUID and contain a title + messages.
"""
import json
import os
import uuid
import re
from datetime import datetime
from typing import List, Optional

from app.logger import get_logger
from app.memory.models import Message

log = get_logger("storage")

SESSIONS_DIR = "chat_sessions"


def _ensure_dir() -> None:
    os.makedirs(SESSIONS_DIR, exist_ok=True)


# ── Session file helpers ────────────────────────────────────────────────────

def session_path(student_id: int, session_id: str) -> str:
    user_dir = os.path.join(SESSIONS_DIR, f"student_{student_id}")
    os.makedirs(user_dir, exist_ok=True)
    return os.path.join(user_dir, f"{session_id}.json")


def new_session_id() -> str:
    return str(uuid.uuid4())


def _make_title(first_user_message: str) -> str:
    """Generate a short, readable title from the first user message."""
    # Strip special chars, trim to ~50 chars
    clean = re.sub(r"[^\w\s]", "", first_user_message).strip()
    words = clean.split()
    title = " ".join(words[:8])          # first 8 words
    if len(title) > 50:
        title = title[:47] + "…"
    return title.title() if title else "Untitled Chat"


# ── Save / load ──────────────────────────────────────────────────────────────

def save_session(student_id: int, session_id: str, title: str, messages: List[Message], attached_document: Optional[str] = None) -> None:
    """Save the full session (title + messages + docs) to its JSON file."""
    data = {
        "id":         session_id,
        "title":      title,
        "updated_at": datetime.now().isoformat(),
        "attached_document": attached_document,
        "messages":   [{"role": m.role, "content": m.content} for m in messages],
    }
    try:
        with open(session_path(student_id, session_id), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log.error("Failed to save session %s: %s", session_id, e)


def load_session(student_id: int, session_id: str) -> Optional[dict]:
    """Load a session dict {id, title, updated_at, messages: [Message]}."""
    path = session_path(student_id, session_id)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["messages"] = [
            Message(role=m["role"], content=m["content"])
            for m in data.get("messages", [])
            if "role" in m and "content" in m
        ]
        return data
    except Exception as e:
        log.error("Failed to load session %s: %s", session_id, e)
        return None


def list_sessions(student_id: int) -> List[dict]:
    """Return all sessions sorted newest-first for the student. Each entry: {id, title, updated_at}."""
    user_dir = os.path.join(SESSIONS_DIR, f"student_{student_id}")
    os.makedirs(user_dir, exist_ok=True)
    results = []
    for fname in os.listdir(user_dir):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(user_dir, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            results.append({
                "id":         data.get("id", fname[:-5]),
                "title":      data.get("title", "Untitled Chat"),
                "updated_at": data.get("updated_at", ""),
                "attached_document": data.get("attached_document"),
            })
        except Exception:
            pass
    results.sort(key=lambda x: x["updated_at"], reverse=True)
    return results


def delete_session(student_id: int, session_id: str) -> None:
    path = session_path(student_id, session_id)
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        log.error("Failed to delete session %s: %s", session_id, e)

def rename_session(student_id: int, session_id: str, new_title: str) -> None:
    path = session_path(student_id, session_id)
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["title"] = new_title
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log.error("Failed to rename session %s: %s", session_id, e)


# ── Legacy shim — keep old code from crashing during transition ─────────────
HISTORY_FILE = "chat_history.json"

def save_history(messages):  # noqa – legacy shim, do nothing
    pass

def load_history():          # noqa – legacy shim, always return empty
    return []

def clear_history_file():    # noqa – legacy shim
    pass
