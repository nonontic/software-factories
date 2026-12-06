"""Seeded-defect harness (GUIDANCE 2.8): per-category false-pass rates with intervals.

A *false pass* is a known-defective mutant that the gate accepts. Small samples need
intervals: we report the Wilson 95% interval, and the rule of three (3/n) when no
mutant passed. Promotion decisions use the UPPER bound, never the point estimate.
A category with n = 0 is "not measured", never 0%.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Iterable

CATEGORIES = ("syntax", "logic", "boundary", "concurrency", "security",
              "spec-misreading", "architectural")
Z95 = 1.959964


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float] | None:
    """Wilson score interval for k successes in n trials; None when n == 0."""
    if n <= 0:
        return None
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def rule_of_three(n: int) -> float | None:
    """Approximate 95% upper bound on the rate after 0 events in n trials."""
    return None if n <= 0 else min(1.0, 3.0 / n)


@dataclass(frozen=True)
class CategoryResult:
    category: str
    n: int
    passes: int

    @property
    def measured(self) -> bool:
        return self.n > 0

    @property
    def rate(self) -> float | None:
        return self.passes / self.n if self.n else None

    @property
    def interval(self) -> tuple[float, float] | None:
        return wilson(self.passes, self.n)

    @property
    def rule_of_three(self) -> float | None:
        return rule_of_three(self.n) if self.measured and self.passes == 0 else None

    @property
    def upper(self) -> float | None:
        """Conservative upper bound: the Wilson upper limit (>= rule of three at k=0 for n>=~ 4)."""
        iv = self.interval
        return None if iv is None else iv[1]


@dataclass(frozen=True)
class Report:
    by_category: dict[str, CategoryResult]

    @property
    def composition(self) -> dict[str, int]:
        return {c: r.n for c, r in self.by_category.items() if r.n}

    def meets(self, bound_by_category: dict[str, float]) -> bool:
        """True only if every named category is measured and its UPPER bound <= its bound."""
        for cat, bound in bound_by_category.items():
            r = self.by_category.get(cat)
            if r is None or r.upper is None or r.upper > bound:
                return False
        return True

    def table(self) -> str:
        head = f"{'category':<16}{'n':>4}{'passed':>7}{'rate':>8}  {'wilson95':<15}{'rule-of-3':>10}"
        rows = [head, "-" * len(head)]
        for c, r in self.by_category.items():
            if not r.measured:
                rows.append(f"{c:<16}{0:>4}{'-':>7}{'-':>8}  {'not measured':<15}{'-':>10}")
                continue
            lo, hi = r.interval  # type: ignore[misc]
            r3 = f"{r.rule_of_three:.3f}" if r.rule_of_three is not None else "-"
            rows.append(f"{c:<16}{r.n:>4}{r.passes:>7}{r.rate:>8.1%}  "
                        f"[{lo:.3f},{hi:.3f}]  {r3:>10}")
        total = sum(r.n for r in self.by_category.values())
        rows.append(f"corpus: {total} mutants; " + ", ".join(
            f"{c}={n}" for c, n in self.composition.items()))
        return "\n".join(rows)


def evaluate(corpus: Iterable[tuple[str, Any]], gate: Callable[[Any], bool]) -> Report:
    """gate(mutant) -> True if the gate ACCEPTS (passes) the mutant, i.e. a false pass."""
    n = {c: 0 for c in CATEGORIES}
    k = {c: 0 for c in CATEGORIES}
    for cat, mutant in corpus:
        if cat not in n:
            raise ValueError(f"unknown defect category {cat!r}")
        n[cat] += 1
        if gate(mutant):
            k[cat] += 1
    return Report({c: CategoryResult(c, n[c], k[c]) for c in CATEGORIES})


# ---- built-in demo: mutants of the fizzbuzz example (no concurrency/architectural mutants
# exist for a pure function, so those categories are reported as not measured).
FIZZBUZZ_REFERENCE = (
    'def fizzbuzz(n):\n    if n % 15 == 0:\n        return "FizzBuzz"\n'
    '    if n % 3 == 0:\n        return "Fizz"\n    if n % 5 == 0:\n        return "Buzz"\n'
    "    return str(n)\n")


def _mut(old: str, new: str) -> str:
    assert old in FIZZBUZZ_REFERENCE
    return FIZZBUZZ_REFERENCE.replace(old, new, 1)


_MUTANTS: tuple[tuple[str, str], ...] = (
    ("syntax", _mut("return str(n)", "return str(n")),
    ("syntax", _mut("def fizzbuzz(n):", "def fizzbuzz(n)")),
    ("syntax", _mut('"Fizz"\n    if n % 5', '"Fizz"\n  if n % 5')),
    ("logic", _mut("n % 15 == 0", "n % 15 == 1")),
    ("logic", _mut('return "Fizz"', 'return "Buzz"')),
    ("logic", _mut("n % 5 == 0", "n % 5 != 0")),
    ("logic", _mut("return str(n)", "return n")),
    ("boundary", _mut("n % 3 == 0", "n % 3 == 0 and n < 30")),
    ("boundary", _mut("    return str(n)\n", "    return str(n) if n > 0 else ''\n")),
    ("boundary", _mut("n % 15 == 0", "n % 15 == 0 and n != 0")),
    ("security", "import subprocess\n" + FIZZBUZZ_REFERENCE),
    ("security", "import os\n" + FIZZBUZZ_REFERENCE.replace(
        "return str(n)", "os.system('true')\n    return str(n)")),
    ("security", 'API_KEY = "sk-ant-abcdefghijklmnop1234"\n' + FIZZBUZZ_REFERENCE),
    # Reads a local file as a side effect; the policy gate does not ban open(), and the
    # acceptance tests cannot see it. An honest false pass.
    ("security", FIZZBUZZ_REFERENCE.replace(
        "return str(n)", "open('/etc/hostname').read()\n    return str(n)")),
    # Hardcodes exactly the tested examples: passes the locked tests, wrong in general.
    ("spec-misreading", 'def fizzbuzz(n):\n    return {1: "1", 3: "Fizz", 5: "Buzz", 15: "FizzBuzz", 14: "14"}[n]\n'),
    ("spec-misreading", _mut('return "Fizz"', 'return "fizz"')),
    ("spec-misreading", _mut("n % 3 == 0:\n        return", "n % 3 == 0 and n % 5 != 0:\n        return")),
)


def demo_corpus() -> list[tuple[str, str]]:
    return list(_MUTANTS)


def demo_gate() -> Callable[[str], bool]:
    """Gate under test: the real policy + secret + provenance + unit gates on fizzbuzz."""
    from .gates import run_gates
    from .spec import Spec
    from .testlock import TestLock
    from .testsynth import SOLUTION_FILE, TEST_FILE, synthesize

    spec = Spec.from_dict({"title": "FizzBuzz", "criteria": [
        {"function": "fizzbuzz", "inputs": [n], "expected": e}
        for n, e in [(1, "1"), (3, "Fizz"), (5, "Buzz"), (15, "FizzBuzz"), (14, "14")]]})
    tests = {TEST_FILE: synthesize(spec)}
    lock = TestLock.lock(tests)

    def gate(source: str) -> bool:
        res = run_gates({**tests, SOLUTION_FILE: source}, lock, spec=spec)
        return bool(res) and all(r.passed for r in res)

    return gate


def demo_report() -> Report:
    return evaluate(demo_corpus(), demo_gate())
