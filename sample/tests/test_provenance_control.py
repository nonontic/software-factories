import json

import pytest

from minifactory import gates
from minifactory.controlplane import ControlPlane, CredentialStore, Halted
from minifactory.factory import AutonomyLevel, Factory
from minifactory.generators import DeterministicMockGenerator
from minifactory.killswitch import KillSwitch
from minifactory.ledger import Ledger
from minifactory.spec import Criterion, Spec, SpecGate
from minifactory.testsynth import TEST_FILE, provenance_of, synthesize


# ---- oracle provenance
def test_each_test_carries_criterion_id(fizz):
    src = synthesize(fizz)
    prov = provenance_of(src)
    assert len(prov) == len(fizz.criteria)
    assert set(prov.values()) == {fizz.criterion_id(i) for i in range(len(fizz.criteria))}


def test_explicit_criterion_id_used():
    s = Spec("T", (Criterion("f", (1,), 2, id="REQ-7"),))
    assert "REQ-7" in provenance_of(synthesize(s)).values()


def test_provenance_gate_passes(fizz):
    assert gates.provenance_gate(fizz, synthesize(fizz)).passed


def test_provenance_gate_fails_criterion_without_test(fizz):
    longer = Spec(fizz.title, fizz.criteria + (Criterion("fizzbuzz", (7,), "7"),))
    r = gates.provenance_gate(longer, synthesize(fizz))
    assert not r.passed and "no test" in r.detail


def test_provenance_gate_fails_test_without_criterion(fizz):
    extra = synthesize(fizz).replace("    def test_001_", "    def test_999_orphan(self):\n        pass\n\n    def test_001_")
    r = gates.provenance_gate(fizz, extra)
    assert not r.passed and "test_999_orphan" in r.detail


def test_run_gates_includes_provenance_when_spec_given(fizz):
    from minifactory.testlock import TestLock
    tests = {TEST_FILE: synthesize(fizz)}
    files = {**tests, "solution.py": "def fizzbuzz(n):\n    return 'x'\n"}
    res = gates.run_gates(files, TestLock.lock(tests), spec=fizz)
    assert "provenance" in [g.name for g in res]


# ---- spec clarity vs validity
def test_contradictory_criteria_invalid():
    s = Spec("T", (Criterion("f", (1,), 1), Criterion("f", (1,), 2), Criterion("f", (2,), 3)))
    rep = SpecGate().assess(s)
    assert rep.validity.valid is False
    assert any("contradict" in i for i in rep.validity.issues)


def test_clarity_and_validity_are_separate_results(fizz):
    rep = SpecGate().assess(fizz)
    assert rep.clarity.accepted and rep.validity.valid
    assert rep.accepted
    # a spec can be clear (unambiguous, well-formed) yet there is a distinct validity record
    assert type(rep.clarity) is not type(rep.validity)


def test_factory_records_clarity_and_validity(fizz, tmp_path):
    led = Ledger()
    Factory(DeterministicMockGenerator(), approver=lambda s, d: True, out_dir=tmp_path,
            ledger=led).run(fizz, AutonomyLevel.L5)
    ev = [e for e in led.entries if e["event"] == "spec_validity"]
    assert ev and ev[0]["valid"] is True
    assert any(e["event"] == "spec_gate" for e in led.entries)


# ---- control plane
def test_halt_refuses_release_and_revokes_credential(fizz, tmp_path):
    led = Ledger()
    creds = CredentialStore()
    token = creds.issue("deploy-bot")
    assert creds.is_valid(token)
    cp = ControlPlane(led, credentials=creds, killswitch=KillSwitch(tmp_path / "kill"))
    cp.halt("incident")
    assert not creds.is_valid(token)
    f = Factory(DeterministicMockGenerator(), approver=lambda s, d: True, out_dir=tmp_path / "out",
                ledger=led, killswitch=KillSwitch(None), controlplane=cp)
    res = f.run(fizz, AutonomyLevel.L5)
    assert res.status == "halted" and not res.shipped
    assert not (tmp_path / "out").exists()
    with pytest.raises(Halted):
        cp.check_deploy()
    with pytest.raises(Halted):
        cp.check_merge()


def test_actions_recorded_individually():
    led = Ledger()
    cp = ControlPlane(led)
    killed, rolled = [], []
    cp.register_terminator(lambda: killed.append(1))
    cp.rollback_handler = lambda target: rolled.append(target)
    cp.terminate("t"); cp.revoke_credentials("r"); cp.freeze_merges("m")
    cp.freeze_deploys("d"); cp.rollback("v1", "rb")
    acts = [e["action"] for e in led.entries if e["event"] == "controlplane"]
    assert acts == ["terminate", "revoke_credentials", "freeze_merges", "freeze_deploys", "rollback"]
    assert killed == [1] and rolled == ["v1"]


def test_freeze_merges_alone_leaves_deploys_open():
    cp = ControlPlane(Ledger())
    cp.freeze_merges("x")
    with pytest.raises(Halted):
        cp.check_merge()
    cp.check_deploy()


def test_unfreeze_does_not_exist_implicitly_halt_is_sticky():
    cp = ControlPlane(Ledger())
    cp.halt("x")
    assert cp.halted
