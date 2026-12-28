# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from .agents import (
    bookings_agent_node,
    executive_agent_node,
    finance_agent_node,
    receptionist_agent_node,
)
from .router import router_node
from .state import AgentState
from .tools import ALL_TOOLS


def build_orchestrator_graph():
    """
    Build the compiled LangGraph Stateful Multi-Agent DAG:
      - Entry `router` node (0ms Fast-Path classification by role & intent)
      - 4 Specialist Agents (`receptionist`, `bookings`, `finance`, `executive`)
      - Decoupled `tools` wrapper with Return-Direct Bypass (~50% token savings on simple client queries)
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("router", router_node)
    workflow.add_node("receptionist_agent", receptionist_agent_node)
    workflow.add_node("bookings_agent", bookings_agent_node)
    workflow.add_node("finance_agent", finance_agent_node)
    workflow.add_node("executive_agent", executive_agent_node)

    raw_tool_node = ToolNode(ALL_TOOLS)

    def tools_wrapper_node(state: AgentState) -> dict[str, Any]:
        result = raw_tool_node.invoke(state)
        tool_messages = result.get("messages", []) if isinstance(result, dict) else list(result)

        role = (state.get("role") or "CLIENT").upper()
        target_agent = state.get("target_agent", "")
        is_simple = state.get("is_simple_query", True)

        # Return-Direct Bypass: skip the 2nd LLM synthesis call (~50% token reduction)
        # ONLY for single, clean, self-contained client tool outputs.
        # Executive/ADMIN flows always return to the agent for multi-step synthesis.
        return_direct = False
        out_messages = list(tool_messages)

        if (
            role != "ADMIN"
            and target_agent != "executive_agent"
            and is_simple
            and len(tool_messages) == 1
        ):
            text = getattr(tool_messages[-1], "content", "")
            if isinstance(text, str) and len(text.strip()) >= 20:
                has_internal_error = any(
                    marker in text.lower()
                    for marker in ("traceback", "exception:", "internal server error")
                )
                if not has_internal_error:
                    return_direct = True
                    out_messages.append(AIMessage(content=text.strip()))

        return {
            "messages": out_messages,
            "return_direct_triggered": return_direct,
        }

    workflow.add_node("tools", tools_wrapper_node)
    workflow.set_entry_point("router")

    workflow.add_conditional_edges(
        "router",
        lambda s: s.get("target_agent", "receptionist_agent"),
        {
            "receptionist_agent": "receptionist_agent",
            "bookings_agent": "bookings_agent",
            "finance_agent": "finance_agent",
            "executive_agent": "executive_agent",
        },
    )

    def should_continue(state: AgentState) -> str:
        messages = state.get("messages", [])
        last_message = messages[-1] if messages else None
        if last_message is not None and getattr(last_message, "tool_calls", None):
            return "tools"
        return END

    for agent_name in (
        "receptionist_agent",
        "bookings_agent",
        "finance_agent",
        "executive_agent",
    ):
        workflow.add_conditional_edges(
            agent_name,
            should_continue,
            {"tools": "tools", END: END},
        )

    def route_after_tools(state: AgentState) -> str:
        if state.get("return_direct_triggered"):
            return END
        return state.get("target_agent", "receptionist_agent")

    workflow.add_conditional_edges(
        "tools",
        route_after_tools,
        {
            END: END,
            "receptionist_agent": "receptionist_agent",
            "bookings_agent": "bookings_agent",
            "finance_agent": "finance_agent",
            "executive_agent": "executive_agent",
        },
    )

    return workflow.compile()
