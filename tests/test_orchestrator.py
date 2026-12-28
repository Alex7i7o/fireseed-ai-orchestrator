# Developed by FireSeed - Fueling Innovation
import unittest

from langchain_core.messages import HumanMessage

from orchestrator.diagnostics import build_diagnostic_ticket
from orchestrator.graph import build_orchestrator_graph
from orchestrator.hitl import resolve_phonetic_match
from orchestrator.resilience import ProviderCandidate, ResilientLLMChain
from orchestrator.router import classify_intent_fast


class TestFireSeedAIOrchestrator(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = build_orchestrator_graph()

    def test_fast_path_router_classifies_intents_with_zero_llm_calls(self) -> None:
        self.assertEqual(classify_intent_fast("Hola!", role="CLIENT"), ("receptionist_agent", True))
        self.assertEqual(
            classify_intent_fast("Quiero ver turnos disponibles", role="CLIENT"),
            ("bookings_agent", True),
        )
        self.assertEqual(
            classify_intent_fast("Cuál es el alias para pagar el abono?", role="CLIENT"),
            ("finance_agent", True),
        )
        self.assertEqual(
            classify_intent_fast("Dame el balance del mes", role="ADMIN"),
            ("executive_agent", False),
        )

    def test_client_booking_query_activates_return_direct_bypass(self) -> None:
        result = self.graph.invoke(
            {
                "messages": [HumanMessage(content="Qué turnos disponibles hay?")],
                "user_id": "client-1",
                "role": "CLIENT",
            }
        )
        self.assertEqual(result["target_agent"], "bookings_agent")
        self.assertTrue(result["return_direct_triggered"])
        self.assertIn("próximos turnos disponibles", result["messages"][-1].content.lower())

    def test_admin_executive_query_skips_return_direct_for_full_synthesis(self) -> None:
        result = self.graph.invoke(
            {
                "messages": [HumanMessage(content="Pasame el reporte ejecutivo de hoy")],
                "user_id": "admin-1",
                "role": "ADMIN",
            }
        )
        self.assertEqual(result["target_agent"], "executive_agent")
        self.assertFalse(result["return_direct_triggered"])
        self.assertIn("Reporte ejecutivo consolidado", result["messages"][-1].content)

    def test_resilience_cascade_fails_over_from_gemini_to_groq_to_heuristic(self) -> None:
        def failing_gemini(_payload):
            raise RuntimeError("429 ResourceExhausted: quota exceeded")

        def working_groq(payload):
            return f"groq-ok:{payload}"

        chain = ResilientLLMChain(
            [
                ProviderCandidate("gemini-2.5-flash", failing_gemini),
                ProviderCandidate("groq-llama-3.3-70b", working_groq),
                ProviderCandidate("local-heuristic", lambda _: "fallback"),
            ]
        )
        outcome = chain.invoke("ping")
        self.assertEqual(outcome.provider, "groq-llama-3.3-70b")
        self.assertTrue(outcome.degraded)
        self.assertEqual(outcome.attempts, ["gemini-2.5-flash", "groq-llama-3.3-70b"])
        self.assertEqual(outcome.response, "groq-ok:ping")

    def test_hitl_phonetic_disambiguation_zones(self) -> None:
        roster = ["Laila Marzzuck", "Sofía Martínez", "Camila Fernández"]

        # Exact/near match -> AUTO_MATCH
        exact = resolve_phonetic_match("Laila Marzzuck", roster)
        self.assertEqual(exact.status, "AUTO_MATCH")
        self.assertEqual(exact.matched_candidate, "Laila Marzzuck")

        # Voice-note typo ("marzuk") -> CONFIRM_REQUIRED (prevents wrong mutation)
        fuzzy = resolve_phonetic_match("marzuk", roster)
        self.assertEqual(fuzzy.status, "CONFIRM_REQUIRED")
        self.assertEqual(fuzzy.matched_candidate, "Laila Marzzuck")

        # Unrelated string -> NO_MATCH
        miss = resolve_phonetic_match("xyzqwerty", roster)
        self.assertEqual(miss.status, "NO_MATCH")
        self.assertIsNone(miss.matched_candidate)

    def test_diagnostic_ticket_differentiates_admin_vs_client(self) -> None:
        exc = RuntimeError("429 RateLimit exceeded on primary model")

        admin_ticket = build_diagnostic_ticket(exc, role="ADMIN")
        self.assertTrue(admin_ticket.ticket_id.startswith("#ERR-"))
        self.assertEqual(admin_ticket.error_category, "RATE_LIMIT_LLM")
        self.assertIn(admin_ticket.ticket_id, admin_ticket.user_facing_message)

        client_ticket = build_diagnostic_ticket(exc, role="CLIENT")
        self.assertNotIn("429", client_ticket.user_facing_message)
        self.assertNotIn("RateLimit", client_ticket.user_facing_message)


if __name__ == "__main__":
    unittest.main()
