# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class DiagnosticTicket:
    ticket_id: str
    error_category: str
    human_diagnosis: str
    user_facing_message: str


def classify_exception(exc: Exception) -> tuple[str, str]:
    """Translate raw technical exceptions into structured categories and human diagnoses."""
    msg = str(exc)
    exc_type = type(exc).__name__

    if "429" in msg or "RateLimit" in msg or "ResourceExhausted" in exc_type:
        return (
            "RATE_LIMIT_LLM",
            "El proveedor de IA superó la cuota de solicitudes por minuto; se activó o requiere fallback.",
        )
    if "timeout" in msg.lower() or "Timeout" in exc_type:
        return (
            "TIMEOUT_LLM",
            "El proveedor de IA excedió el tiempo máximo de respuesta.",
        )
    if "APIKey" in msg or "UNAUTHENTICATED" in msg or "invalid api key" in msg.lower():
        return (
            "AUTH_API_KEY_ERROR",
            "La clave de API configurada es inválida o no está presente en el entorno.",
        )
    if "IntegrityError" in exc_type:
        return (
            "DATABASE_INTEGRITY",
            f"Conflicto de integridad en base de datos: {msg}",
        )
    return ("INTERNAL_ORCHESTRATION_ERROR", f"Error inesperado en el flujo: {msg}")


def build_diagnostic_ticket(exc: Exception, *, role: str = "CLIENT") -> DiagnosticTicket:
    """
    Generate an audit ticket (`#ERR-xxxxxxxx`) and a role-aware response:
    - ADMIN receives actionable technical diagnostics.
    - CLIENT receives an empathetic message with zero internal stacktrace leakage.
    """
    category, diagnosis = classify_exception(exc)
    ticket_id = f"#ERR-{uuid.uuid4().hex[:8].upper()}"

    if (role or "CLIENT").upper() == "ADMIN":
        user_msg = (
            f"Inconveniente técnico detectado ({ticket_id}):\n"
            f"- Categoría: {category}\n"
            f"- Diagnóstico: {diagnosis}"
        )
    else:
        user_msg = (
            "Disculpá, en este momento tengo una demora consultando el sistema. "
            "En unos minutos vuelvo a estar disponible para ayudarte."
        )

    return DiagnosticTicket(
        ticket_id=ticket_id,
        error_category=category,
        human_diagnosis=diagnosis,
        user_facing_message=user_msg,
    )
