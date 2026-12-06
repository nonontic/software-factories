"""Merge risk policy (GUIDANCE 2.9): a vector, never a scalar; prohibitions first.

Six dimensions in 0..1. Risk dimensions (higher is worse) have a maximum; confidence
dimensions (higher is better) have a minimum. Each is checked on its own: nothing is
summed or averaged, so a good dimension can never offset a bad one.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, fields

DIMENSIONS = ("technical_complexity", "change_impact", "security_exposure",
              "business_criticality", "verification_confidence", "historical_reliability")


@dataclass(frozen=True)
class RiskVector:
    technical_complexity: float
    change_impact: float
    security_exposure: float
    business_criticality: float
    verification_confidence: float
    historical_reliability: float

    def __post_init__(self) -> None:
        for f in fields(self):
            v = getattr(self, f.name)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0.0 <= v <= 1.0:
                raise ValueError(f"{f.name} must be in [0, 1], got {v!r}")


@dataclass(frozen=True)
class Decision:
    action: str  # "auto-merge" | "escalate"
    reasons: list = field(default_factory=list)


# (label, pattern over a normalised path)
PROHIBITED_PATHS: tuple[tuple[str, re.Pattern], ...] = (
    ("auth boundary", re.compile(r"(^|[/_.-])(auth|authn|authz|oauth|login|session)([/_.-]|$)", re.I)),
    ("crypto boundary", re.compile(r"(^|[/_.-])(crypto|cryptography|tls|keys?)([/_.-]|$)", re.I)),
    ("secrets boundary", re.compile(r"(^|[/_.-])(secrets?|credentials?)([/_.-]|$)", re.I)),
    ("policy boundary", re.compile(r"(^|[/_.-])(policy|policies)([/_.-]|$)", re.I)),
    ("test-lock or gate code", re.compile(r"(^|/)(testlock|gates|killswitch|controlplane|risk)\.py$", re.I)),
    ("constitution file", re.compile(r"(^|/)[^/]*constitution[^/]*$", re.I)),
)

DEFAULT_MAX = {"technical_complexity": 0.6, "change_impact": 0.5, "security_exposure": 0.3,
               "business_criticality": 0.5}
DEFAULT_MIN = {"verification_confidence": 0.8, "historical_reliability": 0.7}


class MergePolicy:
    def __init__(self, max_risk: dict[str, float] | None = None,
                 min_confidence: dict[str, float] | None = None):
        self.max_risk = {**DEFAULT_MAX, **(max_risk or {})}
        self.min_confidence = {**DEFAULT_MIN, **(min_confidence or {})}

    @staticmethod
    def prohibitions(paths) -> list[str]:
        out = []
        for p in paths:
            norm = str(p).replace("\\", "/")
            for label, pat in PROHIBITED_PATHS:
                if pat.search(norm):
                    out.append(f"hard prohibition: {norm} touches {label}")
        return out

    def decide(self, vector: RiskVector, paths=()) -> Decision:
        banned = self.prohibitions(paths)  # evaluated FIRST, regardless of scores
        if banned:
            return Decision("escalate", banned)
        reasons = []
        for dim, limit in self.max_risk.items():
            if getattr(vector, dim) > limit:
                reasons.append(f"{dim} {getattr(vector, dim):.2f} above threshold {limit:.2f}")
        for dim, floor in self.min_confidence.items():
            if getattr(vector, dim) < floor:
                reasons.append(f"{dim} {getattr(vector, dim):.2f} below threshold {floor:.2f}")
        return Decision("escalate" if reasons else "auto-merge", reasons)
