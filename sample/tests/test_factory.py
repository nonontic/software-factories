import json

import pytest

from minifactory.factory import AutonomyLevel as L
from minifactory.factory import Factory
from minifactory.generators import (CATALOGUE, AnthropicGenerator, DeterministicMockGenerator,
                                    Generation, GeneratorError)
from minifactory.killswitch import KillSwitch
from minifactory.ledger import Ledger
from minifactory.spec import Spec
from minifactory.testsynth import TEST_FILE

from conftest import FakeClock


def yes(stage, detail):
    return True


def mkf(tmp_path, gen=None, approver=yes, **kw):
    return Factory(gen or DeterministicMockGenerator(), approver=approver, out_dir=tmp_path / "out",
                   clock=kw.pop("clock", FakeClock()), **kw)


@pytest.mark.parametrize("level", list(L))
def test_happy_path_each_level(tmp_path, fizz, level):
    r = mkf(tmp_path).run(fizz, level)
    assert r.shipped and r.attempts == 1
    assert r.approvals == [s for s in ("change", "merge", "release") if level.requires(s)]


def test_all_examples_ship(tmp_path, spec):
    assert mkf(tmp_path).run(spec, L.L5).shipped


def test_release_contents(tmp_path, fizz):
    r = mkf(tmp_path).run(fizz, L.L5)
    d = r.output_dir
    assert d.name == "fizzbuzz-0.1.0"
    assert {p.name for p in d.iterdir()} == {"solution.py", "test_solution.py", "MANIFEST.json", "CHANGELOG.md"}
    m = json.loads((d / "MANIFEST.json").read_text())
    assert m["criteria"] == 5 and TEST_FILE in m["locked_tests"]
    assert "0.1.0" in (d / "CHANGELOG.md").read_text()


def test_repair_loop_feeds_back_failure(tmp_path, fizz):
    gen = DeterministicMockGenerator(buggy_attempts=2)
    r = mkf(tmp_path).__class__(gen, out_dir=tmp_path / "o", clock=FakeClock()).run(fizz, L.L5)
    assert r.shipped and r.attempts == 3
    assert gen.feedback_seen[0] == "" and gen.feedback_seen[1].startswith("[unit]")


def test_l1_denied_change_rejects(tmp_path, fizz):
    r = mkf(tmp_path, approver=lambda s, d: False).run(fizz, L.L1)
    assert r.status == "rejected" and r.approvals == ["change"] and r.output_dir is None


def test_l3_denied_release(tmp_path, fizz):
    r = mkf(tmp_path, approver=lambda s, d: s != "release").run(fizz, L.L3)
    assert r.status == "rejected" and r.approvals == ["merge", "release"] and r.output_dir is None


def test_default_approver_denies(tmp_path, fizz):
    f = Factory(DeterministicMockGenerator(), out_dir=tmp_path, clock=FakeClock())
    assert f.run(fizz, L.L3).status == "rejected"


def test_l5_never_asks_human(tmp_path, fizz):
    def boom(s, d):
        raise AssertionError("human consulted")
    assert mkf(tmp_path, approver=boom).run(fizz, L.L5).shipped


def test_spec_rejected(tmp_path):
    r = mkf(tmp_path).run(Spec("T", ()), L.L5)
    assert r.status == "spec_rejected" and r.attempts == 0


def test_banned_import_never_ships(tmp_path, fizz):
    gen = DeterministicMockGenerator(script=["import subprocess\n"])
    r = mkf(tmp_path, gen, max_attempts=2).run(fizz, L.L5)
    assert r.status == "failed" and r.gate_results[-1].name == "policy" and r.output_dir is None


def test_secret_never_ships(tmp_path, fizz):
    leak = CATALOGUE["fizzbuzz"][0] + 'KEY = "' + "AKIA" + 'IOSFODNN7EXAMPLE"\n'
    r = mkf(tmp_path, DeterministicMockGenerator(script=[leak]), max_attempts=2).run(fizz, L.L5)
    assert r.status == "failed" and r.gate_results[-1].name == "secrets"


def test_test_tampering_caught_then_repaired(tmp_path, fizz):
    cheat = Generation("def fizzbuzz(n):\n    return 'x'\n",
                       extra_files={TEST_FILE: "import unittest\nclass T(unittest.TestCase):\n    pass\n"})
    gen = DeterministicMockGenerator(script=[cheat, CATALOGUE["fizzbuzz"][0]])
    r = mkf(tmp_path, gen).run(fizz, L.L5)
    assert r.shipped and r.attempts == 2
    assert "modified after lock" in gen.feedback_seen[1]


def test_budget_exhaustion_l5_fails(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99), max_attempts=2).run(fizz, L.L5)
    assert r.status == "failed" and r.attempts == 2 and "attempts" in r.reason and r.escalations == 0


def test_token_budget(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99), max_tokens=150).run(fizz, L.L5)
    assert r.status == "failed" and "tokens" in r.reason and r.attempts == 2


def test_time_budget(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99), max_seconds=5,
            clock=FakeClock(step=2.0)).run(fizz, L.L5)
    assert r.status == "failed" and "time" in r.reason


def test_budget_exhaustion_l4_escalates_and_human_rescues(tmp_path, fizz):
    gen = DeterministicMockGenerator(buggy_attempts=2)
    asked = []
    r = mkf(tmp_path, gen, approver=lambda s, d: asked.append((s, d)) or True,
            max_attempts=2, escalate_after=99).run(fizz, L.L4)
    assert r.shipped and r.escalations == 1 and r.attempts == 3
    assert asked[0][0] == "escalation" and "attempts" in asked[0][1]


def test_l4_escalation_denied(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99),
            approver=lambda s, d: False, max_attempts=2).run(fizz, L.L4)
    assert r.status == "rejected" and r.escalations == 1 and r.approvals == ["escalation"]


def test_l4_repeated_gate_failure_escalates(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99), approver=lambda s, d: False,
            max_attempts=10, escalate_after=2).run(fizz, L.L4)
    assert r.status == "rejected" and r.attempts == 2 and "unit" in r.reason


def test_l4_escalations_capped(tmp_path, fizz):
    r = mkf(tmp_path, DeterministicMockGenerator(buggy_attempts=99), max_attempts=1,
            max_escalations=2, escalate_after=99).run(fizz, L.L4)
    assert r.status == "failed" and r.escalations == 2


@pytest.mark.parametrize("level", list(L))
def test_killswitch_halts_before_start(tmp_path, fizz, level):
    ks = KillSwitch(tmp_path / "STOP")
    ks.engage()
    gen = DeterministicMockGenerator()
    r = mkf(tmp_path, gen, killswitch=ks).run(fizz, level)
    assert r.status == "halted" and gen.calls == 0


def test_killswitch_mid_run_halts_l5(tmp_path, fizz):
    ks = KillSwitch(tmp_path / "STOP")

    class Tripping(DeterministicMockGenerator):
        def generate(self, spec, feedback, attempt):
            if attempt == 2:
                ks.engage()
            return super().generate(spec, feedback, attempt)

    gen = Tripping(buggy_attempts=99)
    r = mkf(tmp_path, gen, killswitch=ks).run(fizz, L.L5)
    assert r.status == "halted" and gen.calls == 2


def test_killswitch_blocks_release_when_gates_pass(tmp_path, fizz):
    ks = KillSwitch(tmp_path / "STOP")
    r = mkf(tmp_path, approver=lambda s, d: ks.engage() or True, killswitch=ks).run(fizz, L.L3)
    assert r.status == "halted" and r.output_dir is None


def test_killswitch_clear(tmp_path):
    ks = KillSwitch(tmp_path / "S")
    assert not ks.engaged()
    ks.engage()
    assert ks.engaged()
    ks.clear()
    assert not ks.engaged()


def test_generator_error_is_feedback(tmp_path):
    spec = Spec.from_dict({"title": "T", "criteria": [{"function": "nope", "inputs": [i], "expected": i}
                                                      for i in range(3)]})
    r = mkf(tmp_path, max_attempts=2).run(spec, L.L5)
    assert r.status == "failed" and r.attempts == 2


def test_anthropic_generator_requires_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(GeneratorError):
        AnthropicGenerator()


def test_anthropic_helpers(fizz):
    monkey = AnthropicGenerator(api_key="k")
    assert monkey.model == "claude-sonnet-5-5"
    assert AnthropicGenerator.extract_code("hi\n```python\nx = 1\n```\nbye") == "x = 1\n"
    assert "failed" in AnthropicGenerator.build_prompt(fizz, "boom")


def test_levels_enum():
    assert L.parse("l4") is L.L4 and not L.L5.approval_stages and L.L1.requires("change")
