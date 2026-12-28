# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

from langchain_core.tools import tool

# Lightweight in-memory demo store so the orchestrator runs standalone without a DB.
# When mounted as a plugin inside `fireseed-booking-core`, tools delegate to BookingService.
DEMO_SLOTS = [
    {"id": 101, "title": "Pilates Reformer — Lunes 18:00 hs", "spots_available": 2},
    {"id": 102, "title": "Pilates Reformer — Miércoles 19:00 hs", "spots_available": 1},
    {"id": 103, "title": "Pilates Reformer — Viernes 10:00 hs", "spots_available": 4},
]

DEMO_PLANS = [
    {"name": "Plan 4 clases/mes", "price_ars": 42000},
    {"name": "Plan 8 clases/mes", "price_ars": 72000},
    {"name": "Plan 12 clases/mes", "price_ars": 96000},
]


@tool
def consultar_turnos_disponibles() -> str:
    """Consulta los próximos turnos con cupo disponible en la agenda."""
    lines = ["Estos son los próximos turnos disponibles:"]
    for slot in DEMO_SLOTS:
        lines.append(f"- [{slot['id']}] {slot['title']} ({slot['spots_available']} lugares libres)")
    return "\n".join(lines)


@tool
def consultar_planes_y_alias() -> str:
    """Devuelve los planes vigentes y el alias oficial para señas por transferencia."""
    lines = ["Planes vigentes (vigencia 30 días):"]
    for plan in DEMO_PLANS:
        lines.append(f"- {plan['name']}: ${plan['price_ars']:,}".replace(",", "."))
    lines.append("Alias oficial para transferencias: estudio.demo.mp")
    return "\n".join(lines)


@tool
def obtener_resumen_ejecutivo() -> str:
    """Genera un resumen operativo de ocupación y consultas para el rol ADMIN."""
    total_spots = sum(s["spots_available"] for s in DEMO_SLOTS)
    return (
        f"Resumen ejecutivo del día: {len(DEMO_SLOTS)} turnos activos publicados, "
        f"{total_spots} lugares libres totales y tasa de autogestión en 100%."
    )


ALL_TOOLS = [
    consultar_turnos_disponibles,
    consultar_planes_y_alias,
    obtener_resumen_ejecutivo,
]
