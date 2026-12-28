# Developed by FireSeed - Fueling Innovation
"""Interactive CLI demo to test the LangGraph multi-agent orchestrator locally with zero API keys."""
from langchain_core.messages import HumanMessage

from orchestrator import build_orchestrator_graph


def main() -> None:
    graph = build_orchestrator_graph()
    samples = [
        ("CLIENT", "Hola!"),
        ("CLIENT", "Qué turnos disponibles hay esta semana?"),
        ("CLIENT", "Cuánto salen los planes y cuál es el alias?"),
        ("ADMIN", "Pasame el resumen ejecutivo de ocupación del día"),
    ]

    for role, prompt in samples:
        result = graph.invoke(
            {
                "messages": [HumanMessage(content=prompt)],
                "user_id": "demo-user",
                "role": role,
            }
        )
        print(f"\n[{role}] Usuario: {prompt}")
        print(f" -> Agente: {result.get('target_agent')} | Return-Direct: {result.get('return_direct_triggered', False)}")
        print(f" -> Respuesta:\n{result['messages'][-1].content}")


if __name__ == "__main__":
    main()
