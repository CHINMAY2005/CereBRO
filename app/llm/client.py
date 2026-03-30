"""
LLM client using the official ollama Python SDK.
Intent routing is instant (keyword-based) — no double LLM call.
"""
import webbrowser
import ollama

from app.config import OLLAMA_MODEL
from app.logger import get_logger
from app.prompts.loader  import load_prompt
from app.tools.calculator import is_math_query, calculate
from app.tools.web_search   import web_search
from app.tools.query_router import classify_intent, extract_site
from app.tools.system_tools import handle_system_command
from app.rag import retrieve_context

log = get_logger("llm.client")

_qa_prompt = load_prompt("qa.txt")

_SYSTEM_PROMPT = (
    "You are a helpful, knowledgeable AI desktop assistant. "
    "Be concise, accurate, and direct. Never say 'I don't know' for factual "
    "general-knowledge questions — answer from your training data."
)


def rag_chat_completion(
    question:  str,
    memory=None,       # ConversationMemory | None
    on_token=None,     # Callable[[str], None] | None
) -> str:
    question = question.strip()
    q_lower  = question.lower()

    # ── 1. MATH (instant) ─────────────────────────────────────────────────
    if is_math_query(q_lower):
        log.info("Intent: math")
        return calculate(q_lower)

    # ── 2. INTENT (instant keyword) ───────────────────────────────────────
    intent = classify_intent(q_lower)
    log.info("Intent: %s | %s", intent, question[:60])

    # ── 3. WEBSITE / SYSTEM ───────────────────────────────────────────────
    if intent == "system":
        return handle_system_command(question)

    # ── 4. BUILD CONTEXT / USER MESSAGE ──────────────────────────────────
    if intent == "web":
        context = web_search(question)
        user_content = (
            f"You have access to the following LIVE web search results retrieved RIGHT NOW.\n"
            f"You MUST answer using ONLY this information. Do NOT use your training data cutoff.\n"
            f"Do NOT say you cannot browse the internet — you already have the search results below.\n"
            f"Provide a detailed, comprehensive synthesis of the information.\n\n"
            f"LIVE WEB RESULTS:\n{context}\n\n"
            f"Question: {question}"
        )
    elif intent == "general":
        context = ""
        try:
            from app.rag import vector_store
            if vector_store.count() > 0:
                context = retrieve_context(question)
        except Exception as e:
            log.warning("RAG retrieval failed: %s", e)

        if context.strip():
            user_content = _qa_prompt.format(context=context, question=question)
        else:
            user_content = question
    else:
        user_content = question

    # ── 5. BUILD MESSAGES LIST ────────────────────────────────────────────
    if memory is not None:
        messages = memory.to_ollama_messages()
        if messages and messages[-1]["role"] == "user":
            messages[-1]["content"] = user_content
        else:
            messages.append({"role": "user", "content": user_content})
    else:
        messages = [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user",   "content": user_content},
        ]

    # ── 6. CALL OLLAMA ────────────────────────────────────────────────────
    try:
        if on_token:
            full = ""
            for chunk in ollama.chat(model=OLLAMA_MODEL, messages=messages, stream=True):
                t = chunk["message"]["content"]
                full += t
                on_token(t)
            return full.strip()
        else:
            return ollama.chat(model=OLLAMA_MODEL, messages=messages)["message"]["content"].strip()
    except Exception as e:
        log.warning("Ollama connection failed: %s", e)
        return "I cannot reach the Ollama service. Please ensure Ollama is installed and running locally."
