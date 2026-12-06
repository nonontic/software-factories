"""Layered verification gates (C-GATES) incl. static/security analysis (C-STATIC).

Cheapest gates run first; the first failure stops the pipeline and its detail
becomes repair feedback.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass

from . import sandbox
from .testlock import TestLock
from .spec import Spec
from .testsynth import SOLUTION_FILE, TEST_FILE, provenance_of, test_names_of

BANNED_IMPORTS = {"subprocess", "socket", "ssl", "http", "urllib", "requests", "ftplib",
                  "smtplib", "telnetlib", "asyncio", "ctypes", "multiprocessing"}
BANNED_CALLS = {"eval", "exec", "compile", "__import__"}
BANNED_OS_ATTRS = {"system", "popen", "spawn", "execv", "execve", "fork", "kill"}

SECRET_PATTERNS = {
    "aws-access-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "anthropic-key": re.compile(r"sk-ant-[A-Za-z0-9_-]{16,}"),
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "generic-secret": re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*=\s*['\"][^'\"]{12,}['\"]"),
}


@dataclass(frozen=True)
class GateResult:
    name: str
    passed: bool
    detail: str = ""


def policy_gate(source: str) -> GateResult:
    """Syntax + AST policy: no process spawning, dynamic execution or network imports."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return GateResult("policy", False, f"syntax error: {exc.msg} (line {exc.lineno})")
    problems = []
    for node in ast.walk(tree):
        mods: list[str] = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods = [node.module]
        for m in mods:
            if m.split(".")[0] in BANNED_IMPORTS:
                problems.append(f"line {node.lineno}: banned import {m!r}")
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in BANNED_CALLS:
                problems.append(f"line {node.lineno}: banned call {f.id}()")
            if (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                    and f.value.id == "os" and f.attr in BANNED_OS_ATTRS):
                problems.append(f"line {node.lineno}: banned call os.{f.attr}()")
    return GateResult("policy", not problems, "; ".join(problems))


def secret_gate(source: str) -> GateResult:
    hits = [name for name, pat in SECRET_PATTERNS.items() if pat.search(source)]
    return GateResult("secrets", not hits, ("possible secret: " + ", ".join(hits)) if hits else "")


def lock_gate(lock: TestLock, files: dict[str, str]) -> GateResult:
    bad = lock.verify(files)
    return GateResult("testlock", not bad, "; ".join(bad))


def provenance_gate(spec: Spec, test_source: str) -> GateResult:
    """Every acceptance criterion needs a test and every test a criterion."""
    prov = provenance_of(test_source)
    names = test_names_of(test_source)
    expected = {spec.criterion_id(i) for i in range(len(spec.criteria))}
    problems = [f"test {n!r} has no acceptance criterion" for n in names
                if n not in prov or prov[n] not in expected]
    covered = {prov[n] for n in names if n in prov}
    problems += [f"criterion {cid} has no test" for cid in sorted(expected - covered)]
    problems += [f"provenance entry {n!r} has no test" for n in sorted(set(prov) - set(names))]
    return GateResult("provenance", not problems, "; ".join(problems))


def unit_gate(files: dict[str, str], timeout: float = 10.0) -> GateResult:
    r = sandbox.run_tests(files, timeout=timeout)
    if r.timed_out:
        return GateResult("unit", False, f"timed out after {timeout}s")
    tail = (r.stderr or r.stdout)[-1200:]
    return GateResult("unit", r.ok, "" if r.ok else tail.strip())


def run_gates(files: dict[str, str], lock: TestLock, timeout: float = 10.0,
              spec: Spec | None = None) -> list[GateResult]:
    """Run gates in order, stopping at the first failure."""
    source = files.get(SOLUTION_FILE, "")
    steps = [
        lambda: policy_gate(source),
        lambda: secret_gate(source),
        lambda: lock_gate(lock, files),
    ]
    if spec is not None:
        steps.append(lambda: provenance_gate(spec, files.get(TEST_FILE, "")))
    steps.append(lambda: unit_gate(files, timeout))
    results: list[GateResult] = []
    for step in steps:
        r = step()
        results.append(r)
        if not r.passed:
            break
    return results


__all__ = ["GateResult", "run_gates", "policy_gate", "secret_gate", "lock_gate", "unit_gate", "provenance_gate",
           "SOLUTION_FILE", "TEST_FILE"]
