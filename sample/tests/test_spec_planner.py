import pytest

from minifactory.planner import CycleError, Plan, Task, plan_for_spec
from minifactory.spec import Criterion, Spec, SpecGate


def mk(*crits, title="T"):
    return Spec(title, tuple(Criterion(*c) for c in crits))


def test_gate_accepts_examples(spec):
    v = SpecGate().check(spec)
    assert v.accepted and v.ambiguity <= 0.25 and not v.issues


def test_gate_rejects_empty():
    v = SpecGate().check(Spec("T", ()))
    assert not v.accepted and v.ambiguity == 1.0


def test_gate_rejects_duplicate():
    v = SpecGate().check(mk(("f", (1,), 1), ("f", (1,), 1), ("f", (2,), 2)))
    assert not v.accepted and any("duplicate" in i for i in v.issues)


def test_gate_rejects_conflict():
    v = SpecGate().check(mk(("f", (1,), 1), ("f", (1,), 2), ("f", (2,), 2)))
    assert not v.accepted and any("ambiguous" in i for i in v.issues)
    assert v.ambiguity > 0.25


def test_gate_rejects_bad_function_name():
    v = SpecGate().check(mk(("not valid", (1,), 1), ("class", (1,), 1), ("g", (1,), 1)))
    assert not v.accepted and len(v.issues) == 2


def test_gate_rejects_unserialisable():
    v = SpecGate().check(mk(("f", (object(),), 1), ("f", (2,), 2), ("f", (3,), 3)))
    assert not v.accepted


def test_gate_rejects_empty_title():
    assert not SpecGate().check(mk(("f", (1,), 1), ("f", (2,), 2), ("f", (3,), 3), title=" ")).accepted


def test_thin_spec_has_nonzero_ambiguity_but_accepted():
    v = SpecGate().check(mk(("f", (1,), 1)))
    assert v.accepted and v.ambiguity == 0.1


def test_from_dict_roundtrip_and_slug():
    s = Spec.from_dict({"title": "Roman Numerals!", "criteria": [{"function": "f", "inputs": [1], "expected": 2}]})
    assert s.slug == "roman-numerals" and s.functions() == ["f"]


def test_toposort_respects_deps():
    p = Plan([Task("c", ("b",)), Task("b", ("a",)), Task("a")])
    assert p.order() == ["a", "b", "c"]


def test_toposort_deterministic_ties():
    p = Plan([Task("z"), Task("a"), Task("m", ("z", "a"))])
    assert p.order() == ["a", "z", "m"]


def test_cycle_rejected():
    with pytest.raises(CycleError):
        Plan([Task("a", ("b",)), Task("b", ("a",))])


def test_self_cycle_rejected():
    with pytest.raises(CycleError):
        Plan([Task("a", ("a",))])


def test_unknown_dep_and_duplicate_rejected():
    with pytest.raises(ValueError):
        Plan([Task("a", ("nope",))])
    with pytest.raises(ValueError):
        Plan([Task("a"), Task("a")])


def test_plan_for_spec_order(fizz):
    order = plan_for_spec(fizz).order()
    assert order[0] == "synthesize_tests" and order[-1] == "package"
    assert order.index("lock_tests") < order.index("generate:fizzbuzz") < order.index("verify")
