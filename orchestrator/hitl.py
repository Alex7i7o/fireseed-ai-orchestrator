# Developed by FireSeed - Fueling Innovation
from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Literal


@dataclass(frozen=True)
class PhoneticMatchResult:
    status: Literal["AUTO_MATCH", "CONFIRM_REQUIRED", "NO_MATCH"]
    query: str
    matched_candidate: str | None
    similarity: float
    alternatives: list[str]


def _normalize(value: str) -> str:
    replacements = {
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "ü": "u",
        "ñ": "n",
    }
    text = value.lower().strip()
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def resolve_phonetic_match(
    query: str,
    candidates: list[str],
    *,
    auto_threshold: float = 0.88,
    confirm_threshold: float = 0.62,
) -> PhoneticMatchResult:
    """
    Human-in-the-Loop (HITL) phonetic disambiguation for noisy voice notes or typos.

    - >= auto_threshold (0.88): safe direct match.
    - confirm_threshold..auto_threshold (0.62..0.88): pauses destructive/mutating
      actions and asks the human operator to confirm the candidate.
    - < confirm_threshold: rejects cleanly to prevent hallucinated mutations.
    """
    norm_query = _normalize(query)
    if not norm_query or not candidates:
        return PhoneticMatchResult("NO_MATCH", query, None, 0.0, [])

    scored: list[tuple[float, str]] = []
    for candidate in candidates:
        norm_cand = _normalize(candidate)
        full_ratio = SequenceMatcher(None, norm_query, norm_cand).ratio()
        token_ratios = [
            SequenceMatcher(None, norm_query, token).ratio()
            for token in norm_cand.split()
        ]
        best_ratio = max([full_ratio, *token_ratios])
        scored.append((round(best_ratio, 4), candidate))

    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_candidate = scored[0]
    alternatives = [cand for score, cand in scored[:3] if score >= confirm_threshold]

    if best_score >= auto_threshold:
        return PhoneticMatchResult("AUTO_MATCH", query, best_candidate, best_score, alternatives)

    if best_score >= confirm_threshold:
        return PhoneticMatchResult(
            "CONFIRM_REQUIRED", query, best_candidate, best_score, alternatives
        )

    return PhoneticMatchResult("NO_MATCH", query, None, best_score, [])
