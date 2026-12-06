"""Command line: `python -m minifactory run SPEC --level L4 --out build/` and `levels`."""
from __future__ import annotations

import argparse
import sys

from .factory import AutonomyLevel, Factory
from .generators import AnthropicGenerator, DeterministicMockGenerator, GeneratorError
from .killswitch import KillSwitch
from .ledger import Ledger
from .spec import Spec


def _prompt_approver(stage: str, detail: str) -> bool:
    try:
        return input(f"[human approval] {stage}: {detail} - approve? [y/N] ").strip().lower() == "y"
    except EOFError:
        return False


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="minifactory")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("levels", help="list autonomy levels and where humans approve")
    sub.add_parser("falsepass", help="seeded-defect false-pass table for the demo corpus")
    r = sub.add_parser("run", help="run the factory loop on a spec")
    r.add_argument("spec")
    r.add_argument("--level", default="L4")
    r.add_argument("--out", default="build")
    r.add_argument("--generator", choices=["mock", "anthropic"], default="mock")
    r.add_argument("--buggy-attempts", type=int, default=0, help="mock: buggy first N attempts")
    r.add_argument("--approve", action="store_true", help="auto-approve human checkpoints")
    r.add_argument("--ledger", help="JSONL ledger path")
    r.add_argument("--kill-file", help="sentinel file; if it exists the loop halts")
    r.add_argument("--max-attempts", type=int, default=5)
    a = p.parse_args(argv)

    if a.cmd == "levels":
        for lv in AutonomyLevel:
            stages = ", ".join(sorted(lv.approval_stages)) or "none (kill switch only)"
            print(f"{lv.name}  {lv.label:<20} human approval: {stages}")
        return 0

    if a.cmd == "falsepass":
        from . import falsepass
        print(falsepass.demo_report().table())
        return 0

    try:
        level = AutonomyLevel.parse(a.level)
    except KeyError:
        print(f"unknown level {a.level!r}; use L1..L5", file=sys.stderr)
        return 2
    spec = Spec.from_file(a.spec)
    try:
        gen = (AnthropicGenerator() if a.generator == "anthropic"
               else DeterministicMockGenerator(buggy_attempts=a.buggy_attempts))
    except GeneratorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    factory = Factory(gen, approver=(lambda s, d: True) if a.approve else _prompt_approver,
                      out_dir=a.out, ledger=Ledger(a.ledger), killswitch=KillSwitch(a.kill_file),
                      max_attempts=a.max_attempts)
    res = factory.run(spec, level)
    print(f"{res.status.upper()} level={level.name} attempts={res.attempts} "
          f"escalations={res.escalations}" + (f" -> {res.output_dir}" if res.output_dir else "")
          + (f" ({res.reason})" if res.reason else ""))
    return 0 if res.shipped else 1
