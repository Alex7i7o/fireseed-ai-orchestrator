# Developed by FireSeed - Fueling Innovation
import logging
from typing import Any

logger = logging.getLogger(__name__)


def on_booking_cancelled_proactive_hook(payload: dict[str, Any]) -> None:
    """
    Reacts to `after_booking_cancel` from `fireseed-booking-core` without
    coupling Core to AI logic (e.g. trigger proactive waitlist notification).
    """
    logger.info(
        "[AI Orchestrator Hook] Slot #%s freed after cancellation of booking #%s (refunded=%s)",
        payload.get("slot_id"),
        payload.get("booking_id"),
        payload.get("refunded"),
    )
