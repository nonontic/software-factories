import pytest

from minifactory.risk import Decision, MergePolicy, RiskVector

GOOD = dict(technical_complexity=0.1, change_impact=0.1, security_exposure=0.1,
            business_criticality=0.1, verification_confidence=0.95, historical_reliability=1.0)


def vec(**kw):
    return RiskVector(**{**GOOD, **kw})


def test_low_risk_auto_merges():
    d = MergePolicy().decide(vec(), ["src/util/strings.py"])
    assert d == Decision("auto-merge", [])


def test_dimensions_validated():
    with pytest.raises(ValueError):
        vec(change_impact=1.5)
    with pytest.raises(ValueError):
        vec(historical_reliability=-0.1)


def test_tiny_auth_change_with_perfect_history_escalates():
    perfect = vec(technical_complexity=0.0, change_impact=0.0, security_exposure=0.0,
                  business_criticality=0.0, verification_confidence=1.0, historical_reliability=1.0)
    d = MergePolicy().decide(perfect, ["src/app/auth/login.py"])
    assert d.action == "escalate"
    assert any("auth" in r for r in d.reasons)


@pytest.mark.parametrize("path", [
    "lib/crypto/keys.py", "config/secrets.yaml", "policy/merge.rego",
    "src/minifactory/testlock.py", "src/minifactory/gates.py", "src/minifactory/killswitch.py",
    "CONSTITUTION.md", "docs/constitution.md",
])
def test_hard_prohibitions(path):
    assert MergePolicy().decide(vec(), [path]).action == "escalate"


def test_prohibition_applies_to_any_touched_path():
    d = MergePolicy().decide(vec(), ["a.py", "b/auth/c.py"])
    assert d.action == "escalate"


@pytest.mark.parametrize("field,value", [
    ("technical_complexity", 0.95), ("change_impact", 0.95), ("security_exposure", 0.95),
    ("business_criticality", 0.95), ("verification_confidence", 0.1), ("historical_reliability", 0.1),
])
def test_one_bad_dimension_cannot_be_offset(field, value):
    d = MergePolicy().decide(vec(**{field: value}), ["src/x.py"])
    assert d.action == "escalate"
    assert any(field in r for r in d.reasons)


def test_not_averaged():
    # mean risk is low, yet one dimension is over its threshold
    v = RiskVector(0.0, 0.0, 0.9, 0.0, 1.0, 1.0)
    assert MergePolicy().decide(v, ["x.py"]).action == "escalate"


def test_all_failing_dimensions_listed():
    d = MergePolicy().decide(vec(change_impact=0.9, security_exposure=0.9), ["x.py"])
    assert len([r for r in d.reasons if "threshold" in r]) == 2
