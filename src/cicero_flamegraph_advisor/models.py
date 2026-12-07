"""Typed data models for cicero-flamegraph-advisor."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class FlameHotspot:
    """Self and inclusive sample breakdown for a single function."""

    function: str
    self_samples: float
    inclusive_samples: float
    self_pct: float
    inclusive_pct: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
