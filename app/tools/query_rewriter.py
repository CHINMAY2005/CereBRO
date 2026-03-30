"""
Conversation-aware query rewriting for RAG.

Before searching the vector store, this module rewrites ambiguous follow-up
queries (e.g. "What about chapter 3?") into self-contained questions using
the recent chat history.  This dramatically improves multi-turn RAG quality.
"""
from __future__ import annotations

import json
import re
from groq import AsyncGroq

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.logger import get_logger

log = get_logger("query_rewriter")

# Pronouns and short references that suggest a follow-up question
_AMBIGUOUS_SIGNALS = re.compile(
    r"\b(it|its|this|that|these|those|they|them|their|he|she|him|her|"
    r"the same|above|previous|earlier|mentioned|the document|the pdf|the file)\b",
    re.IGNORECASE,
)

_REWRITE_SYSTEM_PROMPT = (
    "You are a query rewriter. Given a conversation history and a follow-up "
    "question, rewrite the question into a SELF-CONTAINED search query that "
    "includes all necessary context from the conversation.\n\n"
    "Rules:\n"
    "- Output ONLY the rewritten query, nothing else\n"
    "- Keep it concise (under 50 words)\n"
    "- If the question is already self-contained, return it unchanged\n"
    "- Preserve the user's intent exactly\n"
    "- Include relevant entity names, document names, or topics from history"
)


def _needs_rewriting(query: str, history: list[dict]) -> bool:
    """Heuristic: does the query look like an ambiguous follow-up?"""
    if not history:
        return False

    q = query.strip()

    # Very short queries are often follow-ups
    if len(q.split()) <= 4:
        return True

    # Contains pronouns or references
    if _AMBIGUOUS_SIGNALS.search(q):
        return True

    return False


async def rewrite_query(
    query: str,
    history: list[dict],
    max_history_turns: int = 4,
) -> str:
    """
    Rewrite *query* using conversation *history* to make it self-contained.

    Returns the original query unchanged if:
    - No Groq API key is configured
    - The query doesn't look ambiguous
    - The rewrite fails for any reason
    """
    if not GROQ_API_KEY:
        return query

    if not _needs_rewriting(query, history):
        log.debug("Query appears self-contained, skipping rewrite: %s", query[:60])
        return query

    # Take only the last N messages for context
    recent = history[-(max_history_turns * 2):]

    # Build a compact history summary
    history_text = "\n".join(
        f"{'User' if m.get('role') == 'user' else 'Assistant'}: {m.get('content', '')[:200]}"
        for m in recent
    )

    try:
        client = AsyncGroq(api_key=GROQ_API_KEY)
        response = await client.chat.completions.create(
            messages=[
                {"role": "system", "content": _REWRITE_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Conversation history:\n{history_text}\n\n"
                        f"Follow-up question: {query}\n\n"
                        f"Rewritten query:"
                    ),
                },
            ],
            model=GROQ_MODEL,
            temperature=0.0,
            max_tokens=100,
        )
        rewritten = response.choices[0].message.content.strip()

        if rewritten and len(rewritten) > 3:
            log.info("Query rewritten: '%s' → '%s'", query[:60], rewritten[:60])
            return rewritten
        else:
            return query

    except Exception as e:
        log.warning("Query rewrite failed (using original): %s", e)
        return query
