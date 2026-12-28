# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ProviderCandidate:
    name: str
    invoke_fn: Callable[[Any], Any]


@dataclass
class CascadeResult:
    provider: str
    response: Any
    attempts: list[str]
    degraded: bool


class ResilientLLMChain:
    """
    Multi-model resilience cascade:
      Primary (e.g. Gemini 2.5 Flash) -> Secondary (e.g. Groq Llama 3.3) -> Local Heuristic Fallback.

    Ensures 99.9% conversational availability when a provider hits 429 rate limits or timeouts.
    """

    def __init__(self, providers: list[ProviderCandidate]) -> None:
        if not providers:
            raise ValueError("ResilientLLMChain requires at least one provider.")
        self.providers = providers

    def invoke(self, payload: Any) -> CascadeResult:
        attempts: list[str] = []
        last_error: Exception | None = None

        for idx, candidate in enumerate(self.providers):
            attempts.append(candidate.name)
            try:
                response = candidate.invoke_fn(payload)
                return CascadeResult(
                    provider=candidate.name,
                    response=response,
                    attempts=attempts,
                    degraded=idx > 0,
                )
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "LLM provider '%s' failed (%s: %s). Failing over to next candidate.",
                    candidate.name,
                    type(exc).__name__,
                    exc,
                )

        raise RuntimeError(
            f"All LLM providers in cascade failed ({', '.join(attempts)}): {last_error}"
        ) from last_error
