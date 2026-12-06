import json
import os
import subprocess
import sys
from pathlib import Path

from minifactory import cli
from minifactory.factory import AutonomyLevel as L
from minifactory.factory import Factory
from minifactory.generators import DeterministicMockGenerator
from minifactory.ledger import Ledger

from conftest import EXAMPLES, FakeClock

SRC = str(Path(__file__).resolve().parent.parent / "src")


def run_once(tmp_path, name, spec):
    clock = FakeClock()
    ledger = Ledger(tmp_path / f"{name}.jsonl", clock=clock)
    Factory(DeterministicMockGenerator(buggy_attempts=1), out_dir=tmp_path / name, ledger=ledger,
            clock=clock).run(spec, L.L5)
    return (tmp_path / f"{name}.jsonl").read_text()


def test_ledger_deterministic(tmp_path, fizz):
    a, b = run_once(tmp_path, "a", fizz), run_once(tmp_path, "b", fizz)
    assert a == b and a.endswith("\n")


def test_ledger_content(tmp_path, fizz):
    rows = [json.loads(line) for line in run_once(tmp_path, "a", fizz).splitlines()]
    assert [r["seq"] for r in rows] == list(range(1, len(rows) + 1))
    events = [r["event"] for r in rows]
    assert events[0] == "run_start" and events[-1] == "run_end" and "release" in events
    assert all(r["ts"] >= 1_000_000 for r in rows)
    assert str(tmp_path) not in "".join(json.dumps(r) for r in rows)


def test_ledger_memory_only():
    led = Ledger(clock=lambda: 1.0)
    led.record("x", b=2, a=1)
    assert led.text() == '{"a":1,"b":2,"event":"x","seq":1,"ts":1.0}\n'


def test_cli_levels(capsys):
    assert cli.main(["levels"]) == 0
    out = capsys.readouterr().out
    assert "L5" in out and "Dark Factory" in out and "escalation" in out


def test_cli_run_ships(tmp_path, capsys):
    rc = cli.main(["run", str(EXAMPLES / "roman.json"), "--level", "L4", "--out", str(tmp_path),
                   "--ledger", str(tmp_path / "l.jsonl"), "--buggy-attempts", "1"])
    assert rc == 0 and "SHIPPED" in capsys.readouterr().out
    assert (tmp_path / "roman-numerals-0.1.0" / "solution.py").exists()
    assert (tmp_path / "l.jsonl").exists()


def test_cli_kill_file(tmp_path, capsys):
    stop = tmp_path / "STOP"
    stop.write_text("x")
    rc = cli.main(["run", str(EXAMPLES / "fizzbuzz.json"), "--level", "L5", "--out", str(tmp_path),
                   "--kill-file", str(stop)])
    assert rc == 1 and "HALTED" in capsys.readouterr().out


def test_cli_bad_level(tmp_path):
    assert cli.main(["run", str(EXAMPLES / "fizzbuzz.json"), "--level", "L9"]) == 2


def test_cli_l2_denied_without_tty(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda *_: "n")
    rc = cli.main(["run", str(EXAMPLES / "fizzbuzz.json"), "--level", "L2", "--out", str(tmp_path)])
    assert rc == 1 and "REJECTED" in capsys.readouterr().out


def test_cli_anthropic_without_key(monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert cli.main(["run", str(EXAMPLES / "fizzbuzz.json"), "--generator", "anthropic"]) == 2


def test_cli_module_smoke(tmp_path):
    env = {**os.environ, "PYTHONPATH": SRC}
    p = subprocess.run([sys.executable, "-m", "minifactory", "run", str(EXAMPLES / "slugify.json"),
                        "--level", "L4", "--out", str(tmp_path)], env=env, capture_output=True, text=True)
    assert p.returncode == 0 and "SHIPPED" in p.stdout
    p = subprocess.run([sys.executable, "-m", "minifactory", "levels"], env=env, capture_output=True, text=True)
    assert p.returncode == 0 and "L1" in p.stdout


def test_cli_falsepass_prints_table(capsys):
    assert cli.main(["falsepass"]) == 0
    out = capsys.readouterr().out
    assert "concurrency" in out and "not measured" in out and "syntax" in out
