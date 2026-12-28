# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    """Shared deterministic state flowing across the LangGraph multi-agent DAG."""

    messages: Annotated[list[Any], add_messages]
    user_id: str
    role: str  # "CLIENT" | "INSTRUCTOR" | "ADMIN"
    target_agent: str
    is_simple_query: bool
    return_direct_triggered: bool
    provider_used: str
    pending_confirmation: dict[str, Any] | None
