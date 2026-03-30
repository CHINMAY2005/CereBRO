"""
CereBro LLM Client — Groq only.
All inference goes through the Groq API (cloud). No Ollama dependency.
"""

import json
import datetime
from groq import AsyncGroq

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.logger import get_logger
from app.prompts.loader import load_prompt
from app.rag import retrieve_context
from app.tools.query_rewriter import rewrite_query

log = get_logger("backend.llm")

# ── Startup validation ────────────────────────────────────────────────────────
if not GROQ_API_KEY:
    log.error(
        "GROQ_API_KEY is not set. CereBro requires a Groq API key.\n"
        "Get a free key at: https://console.groq.com\n"
        "Then add it to your .env file: GROQ_API_KEY=gsk_..."
    )

_qa_prompt = load_prompt("qa.txt")
_system_prompt_template = load_prompt("system.txt")

# ── Cached system prompt (rebuilt at most once per minute) ────────────────────
_cached_system_prompt: str = ""
_cached_at: datetime.datetime | None = None


def _build_system_prompt() -> str:
    global _cached_system_prompt, _cached_at
    now = datetime.datetime.now()
    if _cached_system_prompt and _cached_at and (now - _cached_at).seconds < 60:
        return _cached_system_prompt

    today = now.strftime("%A, %B %d, %Y at %I:%M %p")

    try:
        from app.rag import vector_store
        docs = vector_store.list_sources()
        docs_str = ", ".join(docs) if docs else "None"
    except Exception:
        docs_str = "None"

    _cached_system_prompt = (
        _system_prompt_template + "\n\n"
        f"**Current date/time:** {today}\n"
        f"**Uploaded documents available:** {docs_str}"
    )
    _cached_at = now
    return _cached_system_prompt


# ── Groq client (singleton) ───────────────────────────────────────────────────
groq_client = AsyncGroq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


async def process_chat(
    question: str,
    history: list,
    send_chunk_fn,
    source_filter: list[str] | None = None,
):
    """
    Stream a chat response through Groq.

    Args:
        question:        User's message.
        history:         Previous messages [{role, content}, ...].
        send_chunk_fn:   Async callable to push JSON strings to the WebSocket.
        source_filter:   Optional list of document filenames to scope RAG to.

    Returns:
        (full_response_text, unique_citations)
    """
    if not groq_client:
        error_msg = (
            "⚠️ **No Groq API key configured.**\n\n"
            "Please add `GROQ_API_KEY=gsk_...` to your `.env` file and restart the backend.\n"
            "Get a free key at https://console.groq.com"
        )
        await send_chunk_fn(json.dumps({"type": "token", "content": error_msg}))
        return error_msg, []

    question = question.strip()
    citations = []
    user_content = question
    rag_debug = None

    # ── RAG retrieval ─────────────────────────────────────────────────────────
    try:
        from app.rag import vector_store
        if vector_store.count() > 0:
            search_query = await rewrite_query(question, history)
            results = retrieve_context(search_query, source_filter=source_filter)
            if results:
                if "_debug" in results[0]:
                    rag_debug = results[0].pop("_debug")
                    rag_debug["search_query"] = search_query
                    rag_debug["original_query"] = question
                    rag_debug["intent"] = "educational_rag"

                context = "\n\n".join(r["text"] for r in results)
                user_content = _qa_prompt.format(context=context, question=question)

                for r in results:
                    citations.append({"source": r.get("source", "Unknown"), "page": r.get("page", 0)})
    except Exception as e:
        log.warning("RAG retrieval failed: %s", e)

    # ── Build message list ────────────────────────────────────────────────────
    messages = [{"role": "system", "content": _build_system_prompt()}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_content})
    messages.append({"role": "system", "content": "FINAL REMINDER: If the user's question asks for information not found in the textbook context or is completely off-topic (e.g., 'What is the capital of France?'), you MUST reply EXACTLY with: 'I can only answer questions related to your study materials.' Do NOT provide any other information, hints, or Socratic guidance."})

    # ── Stream from Groq ──────────────────────────────────────────────────────
    full_response = ""
    try:
        stream = await groq_client.chat.completions.create(
            messages=messages,
            model=GROQ_MODEL,
            stream=True,
            temperature=0.7,
        )

        first_chunk = True
        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                full_response += content
                payload: dict = {"type": "token", "content": content}
                if first_chunk:
                    payload["model"] = f"Groq • {GROQ_MODEL}"
                    first_chunk = False
                await send_chunk_fn(json.dumps(payload))

    except Exception as e:
        log.error("Groq request failed: %s", e)
        error_msg = (
            f"⚠️ **Groq request failed:** {e}\n\n"
            "Check your API key and internet connection, then try again."
        )
        await send_chunk_fn(json.dumps({"type": "token", "content": error_msg}))
        return error_msg, []

    # ── Send citations + RAG debug ────────────────────────────────────────────
    unique_citations: list = []
    seen: set = set()
    for c in citations:
        key = f"{c['source']}_{c['page']}"
        if key not in seen:
            seen.add(key)
            unique_citations.append(c)

    if unique_citations:
        await send_chunk_fn(json.dumps({"type": "citations", "citations": unique_citations}))

    if rag_debug:
        await send_chunk_fn(json.dumps({"type": "rag_debug", **rag_debug}))

    return full_response, unique_citations
