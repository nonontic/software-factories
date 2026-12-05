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

    def functions(self) -> list[str]:
        seen: list[str] = []
        for c in self.criteria:
            if c.function not in seen:
                seen.append(c.function)
        return seen

    @classmethod
    def from_dict(cls, data: dict) -> "Spec":
        crits = tuple(
            Criterion(c.get("function", ""), tuple(c.get("inputs", ())), c.get("expected"))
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
