"""Specification and Specification Gate (C-SPECGATE).

A Spec carries acceptance criteria as *executable examples* (function name,
inputs, expected output). The SpecGate refuses specs that cannot be turned into
unambiguous tests and reports an ambiguity score in [0, 1].
"""
from __future__ import annotations

import json
import keyword
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Criterion:
    function: str
    inputs: tuple
    expected: Any
    id: str = ""  # optional stable id; defaults to AC-NNN by position (see Spec.criterion_id)

    def key(self) -> str:
        """Identity of the *question* being asked (function + inputs)."""
        return json.dumps([self.function, list(self.inputs)], sort_keys=True)


@dataclass(frozen=True)
class Spec:
    title: str
    criteria: tuple[Criterion, ...] = field(default_factory=tuple)
    description: str = ""

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-") or "spec"

    def criterion_id(self, index: int) -> str:
        """Stable id of the criterion at `index`: its explicit id, else AC-001, AC-002..."""
        return self.criteria[index].id or f"AC-{index + 1:03d}"

    def functions(self) -> list[str]:
        seen: list[str] = []
        for c in self.criteria:
            if c.function not in seen:
                seen.append(c.function)
        return seen

    @classmethod
    def from_dict(cls, data: dict) -> "Spec":
        crits = tuple(
            Criterion(c.get("function", ""), tuple(c.get("inputs", ())), c.get("expected"),
                      c.get("id", ""))
            for c in data.get("criteria", [])
        )
        return cls(data.get("title", ""), crits, data.get("description", ""))

    @classmethod
    def from_file(cls, path: str | Path) -> "Spec":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


@dataclass(frozen=True)
class SpecVerdict:
    accepted: bool
    ambiguity: float
    issues: tuple[str, ...]


class SpecGate:
    """Rejects specs with no criteria, or with duplicate/conflicting/invalid ones."""

    def __init__(self, max_ambiguity: float = 0.25):
        self.max_ambiguity = max_ambiguity

    def check(self, spec: Spec) -> SpecVerdict:
        issues: list[str] = []
        if not spec.title.strip():
            issues.append("title is empty")
        if not spec.criteria:
            issues.append("no acceptance criteria")
            return SpecVerdict(False, 1.0, tuple(issues))

        flagged: set[int] = set()
        seen: dict[str, tuple[int, Any]] = {}
        for i, c in enumerate(spec.criteria):
            if not c.function.isidentifier() or keyword.iskeyword(c.function):
                issues.append(f"criterion {i}: invalid function name {c.function!r}")
                flagged.add(i)
            try:
                json.dumps([list(c.inputs), c.expected])
            except (TypeError, ValueError):
                issues.append(f"criterion {i}: inputs/expected not JSON-serialisable")
                flagged.add(i)
                continue
            k = c.key()
            if k in seen:
                j, prev = seen[k]
                if prev == c.expected:
                    issues.append(f"criterion {i}: duplicate of criterion {j}")
                else:
                    issues.append(f"criterion {i}: ambiguous, conflicts with criterion {j}")
                flagged.update({i, j})
            else:
                seen[k] = (i, c.expected)

        score = len(flagged) / len(spec.criteria)
        if len(spec.criteria) < 3:  # thin coverage is itself a (mild) ambiguity
            score = min(1.0, score + 0.1)
        score = round(score, 3)
        return SpecVerdict(not issues and score <= self.max_ambiguity, score, tuple(issues))


@dataclass(frozen=True)
class ValidityVerdict:
    """Spec *validity* (is the spec internally consistent?), distinct from clarity."""
    valid: bool
    issues: tuple[str, ...]


@dataclass(frozen=True)
class SpecAssessment:
    clarity: SpecVerdict      # ambiguity / well-formedness
    validity: ValidityVerdict  # internal consistency

    @property
    def accepted(self) -> bool:
        return self.clarity.accepted and self.validity.valid


def check_validity(spec: Spec) -> ValidityVerdict:
    """Internal consistency: no contradictory criteria (same input, different expected
    output) and no duplicate criterion ids. Clarity does not imply validity, nor vice versa."""
    issues: list[str] = []
    seen: dict[str, tuple[int, Any]] = {}
    ids: dict[str, int] = {}
    for i, c in enumerate(spec.criteria):
        cid = spec.criterion_id(i)
        if cid in ids:
            issues.append(f"criterion {i}: duplicate id {cid!r} (also criterion {ids[cid]})")
        ids[cid] = i
        try:
            k = c.key()
            json.dumps(c.expected)
        except (TypeError, ValueError):
            continue
        if k in seen and seen[k][1] != c.expected:
            issues.append(f"criterion {i}: contradicts criterion {seen[k][0]} "
                          f"(same input, different expected output)")
        seen.setdefault(k, (i, c.expected))
    return ValidityVerdict(not issues, tuple(issues))


def _assess(self: SpecGate, spec: Spec) -> SpecAssessment:
    """Clarity and validity as two separate recorded results."""
    return SpecAssessment(self.check(spec), check_validity(spec))


SpecGate.assess = _assess  # type: ignore[attr-defined]
