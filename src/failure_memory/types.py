"""Core types for failure-memory."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class FailureRecord:
    """A recorded failure and its (possibly verified) fix."""

    action: str  # what the agent was doing
    failure: str  # what went wrong
    fix: str = ""  # what worked
    signatures: list[str] = field(default_factory=list)  # match keywords
    verified: bool = False  # fix confirmed working
    failure_id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> FailureRecord:
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in known})


@dataclass
class CheckResult:
    """Pre-action gate result: is this action a known failure pattern?"""

    matched: bool
    record: FailureRecord | None = None
    score: float = 0.0
    message: str = ""

    @property
    def should_block(self) -> bool:
        return self.matched and (self.record is None or self.record.verified)

    def to_dict(self) -> dict[str, Any]:
        return {
            "matched": self.matched,
            "should_block": self.should_block,
            "score": round(self.score, 3),
            "message": self.message,
            "record": self.record.to_dict() if self.record else None,
        }
