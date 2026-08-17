"""Pre-action gate — match a proposed action against known failures."""

from __future__ import annotations

import re
from typing import Iterable

from .types import FailureRecord, CheckResult


_STOP = frozenset("the and for with from this that these those was were have has had will would "
                  "into onto over under about your their what which when where how why".split())


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{3,}", text.lower()) if w not in _STOP}


def signature_score(action: str, record: FailureRecord) -> float:
    """Match strength between a proposed action and a failure record.

    Uses explicit signatures (exact substring wins) plus token overlap
    between the action and the failure's action field.
    """
    action_lower = action.lower()
    for sig in record.signatures:
        if sig.lower() in action_lower:
            return 1.0  # explicit signature match — highest confidence
    ta = _tokens(action)
    tb = _tokens(record.action)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def check_action(store, action: str, threshold: float = 0.35) -> CheckResult:
    """Gate check: does this action match a recorded failure?"""
    best: FailureRecord | None = None
    best_score = 0.0
    for record in store.all():
        score = signature_score(action, record)
        if score > best_score:
            best_score = score
            best = record
    if best is None or best_score < threshold:
        return CheckResult(matched=False, message="no known failure pattern")
    if best.verified:
        return CheckResult(
            matched=True, record=best, score=best_score,
            message=f"BLOCK: action matches verified failure '{best.action}' — "
                    f"fix was '{best.fix[:60]}'")
    return CheckResult(
        matched=True, record=best, score=best_score,
        message=f"WARN: action matches unverified failure '{best.action}' — "
                f"consider the recorded fix '{best.fix[:60]}'")


def failure_report(store) -> list[dict]:
    """Compact listing for CLI/CI."""
    return [
        {"id": r.failure_id, "action": r.action, "verified": r.verified,
         "signatures": r.signatures}
        for r in store.all()
    ]
