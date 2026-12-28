# Developed by FireSeed - Fueling Innovation
from langchain_core.messages import HumanMessage
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orchestrator.diagnostics import build_diagnostic_ticket
from orchestrator.graph import build_orchestrator_graph

_COMPILED_GRAPH = None


def get_compiled_graph():
    global _COMPILED_GRAPH
    if _COMPILED_GRAPH is None:
        _COMPILED_GRAPH = build_orchestrator_graph()
    return _COMPILED_GRAPH


class OrchestratorChatView(APIView):
    """REST endpoint exposed at `/api/ai/chat/` when mounted inside `fireseed-booking-core`."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = str(request.data.get("message", "")).strip()
        if not text:
            return Response(
                {"detail": "El campo 'message' es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        role = getattr(request.user, "role", "CLIENT")
        try:
            graph = get_compiled_graph()
            result = graph.invoke(
                {
                    "messages": [HumanMessage(content=text)],
                    "user_id": str(request.user.pk),
                    "role": role,
                }
            )
            reply = result["messages"][-1].content
            return Response(
                {
                    "reply": reply,
                    "agent": result.get("target_agent"),
                    "return_direct": result.get("return_direct_triggered", False),
                }
            )
        except Exception as exc:
            ticket = build_diagnostic_ticket(exc, role=role)
            return Response(
                {
                    "reply": ticket.user_facing_message,
                    "ticket_id": ticket.ticket_id,
                    "error_category": ticket.error_category,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
