# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

import uuid
from typing import Any

from langchain_core.messages import AIMessage

from .state import AgentState


def receptionist_agent_node(state: AgentState) -> dict[str, Any]:
    return {
        "messages": [
            AIMessage(
                content=(
                    "¡Hola! Soy el asistente virtual de FireSeed. "
                    "Puedo ayudarte a consultar turnos disponibles, planes/pagos o derivarte con atención humana."
                )
            )
        ],
        "provider_used": "heuristic_fast_path",
    }


def bookings_agent_node(state: AgentState) -> dict[str, Any]:
    """Specialist agent for schedule availability & reservations (invokes booking tool)."""
    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "consultar_turnos_disponibles",
                        "args": {},
                        "id": f"call_{uuid.uuid4().hex[:8]}",
                    }
                ],
            )
        ],
        "provider_used": "bookings_specialist",
    }


def finance_agent_node(state: AgentState) -> dict[str, Any]:
    """Specialist agent for pricing, memberships and payment aliases."""
    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "consultar_planes_y_alias",
                        "args": {},
                        "id": f"call_{uuid.uuid4().hex[:8]}",
                    }
                ],
            )
        ],
        "provider_used": "finance_specialist",
    }


def executive_agent_node(state: AgentState) -> dict[str, Any]:
    """
    Executive agent for ADMIN users.
    Never uses Return-Direct Bypass: after tool execution, synthesizes a final executive brief.
    """
    messages = state.get("messages", [])
    last_msg = messages[-1] if messages else None
    if getattr(last_msg, "type", "") == "tool":
        tool_output = getattr(last_msg, "content", "")
        return {
            "messages": [
                AIMessage(
                    content=f"Reporte ejecutivo consolidado:\n{tool_output}\n¿Querés profundizar en algún turno específico?"
                )
            ],
            "provider_used": "executive_synthesizer",
        }

    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "obtener_resumen_ejecutivo",
                        "args": {},
                        "id": f"call_{uuid.uuid4().hex[:8]}",
                    }
                ],
            )
        ],
        "provider_used": "executive_specialist",
    }
