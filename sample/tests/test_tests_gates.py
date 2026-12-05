import pytest

from minifactory import gates, sandbox
from minifactory.generators import CATALOGUE
from minifactory.testlock import TestLock
from minifactory.testsynth import SOLUTION_FILE, TEST_FILE, synthesize


def test_synth_is_valid_python_and_has_one_test_per_criterion(spec):
    src = synthesize(spec)
    compile(src, "t", "exec")
    assert src.count("    def test_") == len(spec.criteria)


def test_synth_deterministic(fizz):
    assert synthesize(fizz) == synthesize(fizz)


def test_lock_detects_change_and_missing(fizz):
    tests = {TEST_FILE: synthesize(fizz)}
    lock = TestLock.lock(tests)
    assert lock.verify(tests) == []
    assert "modified" in lock.verify({TEST_FILE: tests[TEST_FILE] + "# x"})[0]
    assert "missing" in lock.verify({})[0]


def test_lock_json_stable(fizz):
    lock = TestLock.lock({TEST_FILE: synthesize(fizz)})
    assert lock.to_json() == TestLock.lock({TEST_FILE: synthesize(fizz)}).to_json()


@pytest.mark.parametrize("src", [
    "import subprocess\n", "import socket\n", "from urllib.request import urlopen\n",
    "import os\nos.system('ls')\n", "eval('1')\n", "exec('x=1')\n", "__import__('os')\n",
    "import http.client\n",
])
def test_policy_rejects(src):
    r = gates.policy_gate(src)
    assert not r.passed and r.detail


def test_policy_rejects_syntax_error():
    assert "syntax" in gates.policy_gate("def (:\n").detail


def test_policy_accepts_catalogue():
    for good, bad in CATALOGUE.values():
        assert gates.policy_gate(good).passed and gates.policy_gate(bad).passed


def test_secret_gate():
    assert not gates.secret_gate('K = "AKIA" + "x"\nk = "' + "AKIA" + "IOSFODNN7EXAMPLE" + '"').passed
    assert not gates.secret_gate("-----BEGIN RSA PRIVATE KEY-----").passed
    assert not gates.secret_gate('api_key = "abcdefghijklmnop1234"').passed
    assert gates.secret_gate("x = 1").passed


def test_run_gates_all_pass(fizz):
    tests = {TEST_FILE: synthesize(fizz)}
    files = {**tests, SOLUTION_FILE: CATALOGUE["fizzbuzz"][0]}
    res = gates.run_gates(files, TestLock.lock(tests))
    assert [g.name for g in res] == ["policy", "secrets", "testlock", "unit"]
    assert all(g.passed for g in res)


def test_run_gates_unit_failure_gives_feedback(fizz):
    tests = {TEST_FILE: synthesize(fizz)}
    files = {**tests, SOLUTION_FILE: CATALOGUE["fizzbuzz"][1]}
    res = gates.run_gates(files, TestLock.lock(tests))
    assert not res[-1].passed and "FizzBuzz" in res[-1].detail


def test_run_gates_tampered_lock_stops_before_unit(fizz):
    tests = {TEST_FILE: synthesize(fizz)}
    lock = TestLock.lock(tests)
    files = {TEST_FILE: "import unittest\n", SOLUTION_FILE: "x = 1\n"}
    res = gates.run_gates(files, lock)
    assert res[-1].name == "testlock" and not res[-1].passed and len(res) == 3


def test_sandbox_timeout():
    r = sandbox.run_python({"loop.py": "while True: pass\n"}, ["loop.py"], timeout=1)
    assert r.timed_out and not r.ok


def test_sandbox_scrubbed_env_and_isolation():
    code = "import os, sys; print(sorted(os.environ)); print(sys.flags.isolated)"
    r = sandbox.run_python({"e.py": code}, ["e.py"])
    assert r.ok and "HOME" not in r.stdout and "1" in r.stdout.splitlines()[-1]


def test_sandbox_runs_nothing_in_cwd_of_caller(tmp_path):
    r = sandbox.run_python({"p.py": "import os; print(os.getcwd())"}, ["p.py"])
    assert str(tmp_path) not in r.stdout


def test_sandbox_memory_limit():
    pytest.importorskip("resource")
    r = sandbox.run_python({"m.py": "x = bytearray(900_000_000)\n"}, ["m.py"], memory_bytes=200_000_000)
    assert not r.ok
