"""FailureStore — JSONL persistence with learning (verification) support."""

from __future__ import annotations

import json
from pathlib import Path

from .types import FailureRecord


class FailureStore:
    """Append-only JSONL store of failure records.

    Records are immutable; learning (verified flag) rewrites the file with
    the updated flag — records never disappear, they graduate.
    """

    def __init__(self, path: str | Path = "failures.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, action: str, failure: str, fix: str = "",
               signatures: list[str] | None = None, verified: bool = False) -> FailureRecord:
        rec = FailureRecord(action=action, failure=failure, fix=fix,
                            signatures=signatures or [], verified=verified)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec.to_dict(), ensure_ascii=False) + "\n")
        return rec

    def all(self) -> list[FailureRecord]:
        if not self.path.exists():
            return []
        result = []
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    result.append(FailureRecord.from_dict(json.loads(line)))
                except (json.JSONDecodeError, TypeError):
                    continue
        return result

    def get(self, failure_id: str) -> FailureRecord | None:
        for r in self.all():
            if r.failure_id == failure_id:
                return r
        return None

    def verify(self, failure_id: str) -> bool:
        """Mark a fix as verified (the pre-action gate then blocks repeats)."""
        records = self.all()
        found = False
        for r in records:
            if r.failure_id == failure_id:
                r.verified = True
                found = True
        if found:
            with open(self.path, "w", encoding="utf-8") as f:
                for r in records:
                    f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
        return found

    def count(self) -> int:
        return len(self.all())
