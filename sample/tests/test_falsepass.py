import pytest

from minifactory import falsepass as fp


def test_wilson_zero_of_30():
    lo, hi = fp.wilson(0, 30)
    assert lo == 0.0 and hi == pytest.approx(0.1135, abs=1e-3)


def test_wilson_known_value():
    lo, hi = fp.wilson(5, 20)  # standard textbook value
    assert lo == pytest.approx(0.1119, abs=1e-3) and hi == pytest.approx(0.4687, abs=1e-3)


def test_rule_of_three():
    assert fp.rule_of_three(30) == pytest.approx(0.1)


def test_n_zero_is_not_measured():
    assert fp.wilson(0, 0) is None
    assert fp.rule_of_three(0) is None
    rep = fp.evaluate([("logic", "x")], lambda m: False)
    r = rep.by_category["concurrency"]
    assert r.n == 0 and not r.measured and r.rate is None and r.upper is None
    assert "not measured" in rep.table()


def test_zero_passes_reports_rule_of_three_and_wilson():
    corpus = [("logic", i) for i in range(30)]
    rep = fp.evaluate(corpus, lambda m: False)
    r = rep.by_category["logic"]
    assert (r.n, r.passes, r.rate) == (30, 0, 0.0)
    assert r.rule_of_three == pytest.approx(0.1)
    assert r.upper == pytest.approx(0.1135, abs=1e-3)


def test_meets_uses_upper_bound_not_point_estimate():
    corpus = [("logic", i) for i in range(30)]
    rep = fp.evaluate(corpus, lambda m: False)  # point estimate 0%
    assert not rep.meets({"logic": 0.05})
    assert rep.meets({"logic": 0.12})


def test_meets_fails_for_unmeasured_category():
    rep = fp.evaluate([("logic", 1)] * 100, lambda m: False)
    assert not rep.meets({"concurrency": 0.5})


def test_composition_and_unknown_category():
    rep = fp.evaluate([("logic", 1), ("logic", 2), ("syntax", 3)], lambda m: m == 1)
    assert rep.composition == {"syntax": 1, "logic": 2}
    assert rep.by_category["logic"].passes == 1
    with pytest.raises(ValueError):
        fp.evaluate([("nonsense", 1)], lambda m: False)


def test_demo_corpus_and_gate():
    corpus = fp.demo_corpus()
    cats = {c for c, _ in corpus}
    assert {"syntax", "logic", "boundary", "security", "spec-misreading"} <= cats
    assert "concurrency" not in cats and "architectural" not in cats
    rep = fp.evaluate(corpus, fp.demo_gate())
    assert rep.by_category["syntax"].passes == 0
    assert rep.by_category["logic"].passes == 0
    assert rep.by_category["concurrency"].n == 0
    # honest demo: some defects do slip through the gates
    assert sum(r.passes for r in rep.by_category.values()) >= 1
    assert fp.demo_gate()(fp.FIZZBUZZ_REFERENCE) is True
