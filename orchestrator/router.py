# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

import re
from typing import Any

from .state import AgentState

PURE_GREETINGS = {
    "hola",
    "hola!",
    "buenas",
    "buen dia",
    "buen día",
    "buenas tardes",
    "buenas noches",
    "que tal",
    "qué tal",
}

HUMAN_HANDOFF_PATTERNS = [
    r"\b(hablar|comunicar\w*|pasame|contactar)\b.*?\b(persona|humano|recepci[oó]n|alguien|real)\b",
    r"\b(queja|reclamo|inconveniente)\b",
    r"\bpersona\s+real\b",
    r"\bno\s+quiero\s+(un\s+|el\s+)?bot\b",
]

BOOKING_PATTERNS = [
    r"\bturnos?\b",
    r"\bhorarios?\b",
    r"\bdisponib\w*",
    r"\breserv\w*",
    r"\bcancel\w*",
    r"\breprogram\w*",
    r"\bcupos?\b",
    r"\bclases?\b",
]

FINANCE_PATTERNS = [
    r"\bprecios?\b",
    r"\bcu[aá]nto\s+(sale|cuesta)\b",
    r"\bplanes?\b",
    r"\babonos?\b",
    r"\bpag(ar|os?)\b",
    r"\btransfer\w*",
    r"\balias\b",
    r"\bcbu\b",
    r"\bcr[eé]ditos?\b",
]


def _extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [p.get("text", "") if isinstance(p, dict) else str(p) for p in content]
        return " ".join(parts)
    return str(content or "")


def classify_intent_fast(text: str, role: str = "CLIENT") -> tuple[str, bool]:
    """
    Zero-latency, zero-token deterministic Fast-Path router.

    Returns:
        (target_agent, is_simple_query)
    """
    normalized = text.lower().strip()
    role_upper = (role or "CLIENT").upper()

    if normalized in PURE_GREETINGS:
        return "receptionist_agent", True

    # Role-based isolation: executives always route to the executive agent (multi-step reasoning)
    if role_upper == "ADMIN":
        return "executive_agent", False

    for pattern in HUMAN_HANDOFF_PATTERNS:
        if re.search(pattern, normalized):
            return "receptionist_agent", True

    for pattern in BOOKING_PATTERNS:
        if re.search(pattern, normalized):
            return "bookings_agent", True

    for pattern in FINANCE_PATTERNS:
        if re.search(pattern, normalized):
            return "finance_agent", True

    return "receptionist_agent", True


def router_node(state: AgentState) -> dict[str, Any]:
    """LangGraph entry node that classifies user intent before invoking any heavy LLM."""
    messages = state.get("messages", [])
    last_user_text = ""
    for msg in reversed(messages):
        msg_type = getattr(msg, "type", "")
        if msg_type in ("human", "user"):
            last_user_text = _extract_text(getattr(msg, "content", ""))
            break

    role = state.get("role", "CLIENT")
    target_agent, is_simple = classify_intent_fast(last_user_text, role=role)
    return {
        "target_agent": target_agent,
        "is_simple_query": is_simple,
    }
