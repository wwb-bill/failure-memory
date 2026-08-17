"""failure-memory — failure memory + pre-action gate (Memory-as-Governance).

2026 shift: memory that merely answers the agent (Memory-as-Tool) is
moving toward memory that deterministically intervenes before actions
(Memory-as-Governance). This library records failures and their fixes,
then warns — or blocks — before an agent repeats a known-failed pattern.

Usage:
    from failure_memory import FailureStore, check_action

    store = FailureStore("failures.jsonl")
    store.record("apply hotfix to prod", "schema mismatch", fix="run migrations first",
                 signatures=["hotfix", "prod"], verified=True)
    result = check_action(store, "apply hotfix to prod now")
    print(result.should_block)  # True
"""

from .types import FailureRecord, CheckResult
from .store import FailureStore
from .match import signature_score, check_action, failure_report

__version__ = "0.1.0"

__all__ = [
    "FailureRecord",
    "CheckResult",
    "FailureStore",
    "signature_score",
    "check_action",
    "failure_report",
]
