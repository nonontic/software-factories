"""The factory loop: generate -> gate -> feedback -> retry within budget.

Ties together C-SPECGATE, C-PLANNER, C-TESTSYN/C-TESTLOCK, C-LLM/C-AGENT (generator),
C-GATES, C-BUDGET, C-KILL, C-TELEMETRY and C-PACKAGER. Autonomy levels (L1-L5)
decide where an injectable human-approval callback is consulted.
"""
from __future__ import annotations

import enum
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .budget import Budget
from .gates import GateResult, run_gates
from .generators import Generator, GeneratorError
from .controlplane import ControlPlane, Halted
from .killswitch import KillSwitch
from .ledger import Ledger
from .planner import plan_for_spec
from .release import package
from .spec import Spec, SpecGate, check_validity
from .testlock import TestLock
from .testsynth import SOLUTION_FILE, TEST_FILE, synthesize

Approver = Callable[[str, str], bool]  # (stage, detail) -> approved?


class AutonomyLevel(enum.Enum):
    L1 = (1, "Assisted", frozenset({"change", "merge", "release"}))
    L2 = (2, "Delegated", frozenset({"change", "merge", "release"}))
    L3 = (3, "Supervised Pipeline", frozenset({"merge", "release"}))
    L4 = (4, "Exception-Based", frozenset({"escalation"}))
    L5 = (5, "Dark Factory", frozenset())

    @property
    def label(self) -> str:
        return self.value[1]

    @property
    def approval_stages(self) -> frozenset[str]:
        return self.value[2]

    def requires(self, stage: str) -> bool:
        return stage in self.approval_stages

    @classmethod
    def parse(cls, text: str) -> "AutonomyLevel":
        return cls[text.upper()]


@dataclass
class RunResult:
    status: str  # shipped | failed | halted | rejected | spec_rejected
    level: AutonomyLevel
    attempts: int = 0
    escalations: int = 0
    output_dir: Path | None = None
    gate_results: list[GateResult] = field(default_factory=list)
    approvals: list[str] = field(default_factory=list)  # stages a human was asked about
    reason: str = ""

    @property
    def shipped(self) -> bool:
        return self.status == "shipped"


class Factory:
    def __init__(self, generator: Generator, approver: Approver | None = None,
                 out_dir: str | Path = "build", ledger: Ledger | None = None,
                 killswitch: KillSwitch | None = None, controlplane: ControlPlane | None = None,
                 clock: Callable[[], float] = time.time,
                 max_attempts: int = 5, max_seconds: float = 120.0, max_tokens: int = 100_000,
                 escalate_after: int = 3, max_escalations: int = 2, sandbox_timeout: float = 10.0,
                 version: str = "0.1.0"):
        self.generator = generator
        self.approver = approver or (lambda stage, detail: False)  # default: deny
        self.out_dir = Path(out_dir)
        self.clock = clock
        self.ledger = ledger or Ledger(clock=clock)
        self.kill = killswitch or KillSwitch(None)
        self.cp = controlplane
        self.limits = dict(max_attempts=max_attempts, max_seconds=max_seconds, max_tokens=max_tokens)
        self.escalate_after, self.max_escalations = escalate_after, max_escalations
        self.sandbox_timeout, self.version = sandbox_timeout, version

    def run(self, spec: Spec, level: AutonomyLevel) -> RunResult:
        res = RunResult("failed", level)
        log = self.ledger.record
        log("run_start", title=spec.title, level=level.name)

        def ask(stage: str, detail: str) -> bool:
            if not level.requires(stage):
                return True
            res.approvals.append(stage)
            ok = bool(self.approver(stage, detail))
            log("approval", stage=stage, approved=ok)
            return ok

        def finish(status: str, reason: str = "") -> RunResult:
            res.status, res.reason = status, reason
            log("run_end", status=status, attempts=res.attempts, reason=reason)
            return res

        verdict = SpecGate().check(spec)
        log("spec_gate", accepted=verdict.accepted, ambiguity=verdict.ambiguity,
            issues=list(verdict.issues))
        if not verdict.accepted:
            return finish("spec_rejected", "; ".join(verdict.issues))

        validity = check_validity(spec)
        log("spec_validity", valid=validity.valid, issues=list(validity.issues))
        if not validity.valid:
            return finish("spec_rejected", "; ".join(validity.issues))

        log("plan", order=plan_for_spec(spec).order())
        tests = {TEST_FILE: synthesize(spec)}
        lock = TestLock.lock(tests)
        log("tests_locked", hashes=lock.hashes)

        budget = Budget(clock=self.clock, **self.limits)
        feedback, streak_gate, streak = "", "", 0
        files: dict[str, str] = {}

        while True:
            if self.kill.engaged():
                log("killswitch")
                return finish("halted", "kill switch engaged")
            if self.cp is not None and self.cp.halted:
                log("controlplane_halt")
                return finish("halted", "control plane halted")

            reason = budget.exhausted() or ""
            if not reason and level is AutonomyLevel.L4 and streak >= self.escalate_after:
                reason = f"gate '{streak_gate}' failed {streak} times in a row"
                streak = 0
            elif reason:
                reason = f"budget exhausted: {reason}"
            if reason:
                if (level is AutonomyLevel.L4 and res.escalations < self.max_escalations):
                    res.escalations += 1
                    log("escalation", reason=reason)
                    if ask("escalation", reason):
                        budget.extend()
                        continue
                    return finish("rejected", f"escalation denied: {reason}")
                return finish("failed", reason)

            attempt = res.attempts = budget.start_attempt()
            try:
                gen = self.generator.generate(spec, feedback, attempt)
            except GeneratorError as exc:
                feedback = f"generator error: {exc}"
                log("attempt", n=attempt, generator_error=str(exc))
                streak_gate, streak = ("generator", streak + 1) if streak_gate == "generator" else ("generator", 1)
                continue
            budget.charge_tokens(gen.tokens)
            log("attempt", n=attempt, tokens=gen.tokens)

            if not ask("change", f"attempt {attempt}"):
                return finish("rejected", "change denied")

            files = {**tests, SOLUTION_FILE: gen.source, **gen.extra_files}
            results = run_gates(files, lock, self.sandbox_timeout, spec=spec)
            res.gate_results = results
            for g in results:
                log("gate", n=attempt, gate=g.name, passed=g.passed)
            failed = next((g for g in results if not g.passed), None)
            if failed is None:
                break
            feedback = f"[{failed.name}] {failed.detail}"
            streak = streak + 1 if streak_gate == failed.name else 1
            streak_gate = failed.name

        try:
            if self.cp is not None:
                self.cp.check_merge()
        except Halted as exc:
            log("merge_refused", reason=str(exc))
            return finish("halted", str(exc))
        if not ask("merge", f"attempt {res.attempts} passed all gates"):
            return finish("rejected", "merge denied")
        if not ask("release", spec.title):
            return finish("rejected", "release denied")
        try:
            if self.cp is not None:
                self.cp.check_deploy()
        except Halted as exc:
            log("release_refused", reason=str(exc))
            return finish("halted", str(exc))
        if self.kill.engaged():  # honoured at every level, even L5, right up to release
            log("killswitch")
            return finish("halted", "kill switch engaged before release")

        out = package(self.out_dir, spec, files[SOLUTION_FILE], tests[TEST_FILE], lock,
                      self.version, self.clock())
        res.output_dir = out
        log("release", dir=out.name)
        return finish("shipped")
