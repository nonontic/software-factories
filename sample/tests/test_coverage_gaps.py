"""Coverage for behaviour not exercised elsewhere: sandbox timeout and resource fallback,
testsynth parse fallbacks, AnthropicGenerator request/response handling (fake urlopen only),
and the `python -m minifactory` entry point. Fully offline and deterministic."""
import importlib.util
import json
import os
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

from minifactory import sandbox
from minifactory.factory import AutonomyLevel
from minifactory.generators import AnthropicGenerator, GeneratorError
from minifactory.spec import Spec
from minifactory.testsynth import provenance_of
from minifactory.testsynth import test_names_of as names_of

from conftest import EXAMPLES

SRC = str(Path(__file__).resolve().parent.parent / "src")
SANDBOX_PY = Path(sandbox.__file__)


# ---- sandbox


def test_sandbox_reports_timeout_with_partial_output():
    code = "import sys, time; print('started', flush=True); time.sleep(30)"
    res = sandbox.run_python({}, ["-c", code], timeout=0.5)
    assert res.timed_out and res.returncode == -9
    assert "started" in res.stdout
    assert res.ok is False


def test_sandbox_nonzero_exit_is_not_ok():
    res = sandbox.run_python({}, ["-c", "import sys; sys.exit(3)"])
    assert not res.timed_out and res.returncode == 3
    assert res.ok is False


def test_sandbox_zero_exit_is_ok_and_clean():
    res = sandbox.run_python({"hello.txt": "x"}, ["-c", "print(open('hello.txt').read())"])
    assert res.ok and res.stdout.strip() == "x"


def test_sandbox_without_resource_module_skips_limits(monkeypatch):
    monkeypatch.setattr(sandbox, "resource", None)
    res = sandbox.run_python({}, ["-c", "print('no-limits')"])
    assert res.ok and res.stdout.strip() == "no-limits"


def test_sandbox_import_fallback_when_resource_missing(monkeypatch):
    # Load a private copy of the module with `resource` made unimportable; the real
    # module object in sys.modules is left untouched.
    monkeypatch.setitem(sys.modules, "resource", None)
    spec = importlib.util.spec_from_file_location("_sandbox_no_resource", SANDBOX_PY)
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, mod)  # dataclasses needs the module registered
    spec.loader.exec_module(mod)
    assert mod.resource is None
    assert mod.run_python({}, ["-c", "print('ok')"]).stdout.strip() == "ok"


# ---- testsynth parse fallbacks


def test_provenance_of_invalid_source_is_empty():
    assert provenance_of("def broken(:\n") == {}


def test_provenance_of_non_literal_value_is_empty():
    assert provenance_of("PROVENANCE = make_map()\n") == {}


def test_provenance_of_non_pairable_literal_is_empty():
    assert provenance_of("PROVENANCE = [1, 2]\n") == {}


def test_provenance_of_missing_assignment_is_empty():
    assert provenance_of("x = 1\n") == {}


def test_names_of_invalid_source_is_empty():
    assert names_of("def test_x(:\n") == []


def test_names_of_lists_test_functions_only():
    src = "def test_a(): pass\ndef helper(): pass\ndef test_b(): pass\n"
    assert names_of(src) == ["test_a", "test_b"]


# ---- AnthropicGenerator (no network: urlopen is replaced by a fake)


class FakeResponse:
    def __init__(self, payload: dict):
        self._raw = json.dumps(payload).encode()

    def read(self, *_):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture
def fizz_spec():
    return Spec.from_file(EXAMPLES / "fizzbuzz.json")


def test_anthropic_generator_requires_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(GeneratorError, match="ANTHROPIC_API_KEY is not set"):
        AnthropicGenerator()


def test_anthropic_generator_reads_key_from_env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    assert AnthropicGenerator().api_key == "test-key"


def test_anthropic_generate_builds_request_and_parses_response(monkeypatch, fizz_spec):
    seen = {}

    def fake_urlopen(req, timeout):
        seen["url"] = req.full_url
        seen["method"] = req.get_method()
        seen["headers"] = {k.lower(): v for k, v in req.header_items()}
        seen["timeout"] = timeout
        seen["body"] = json.loads(req.data.decode())
        return FakeResponse({
            "content": [{"type": "text", "text": "Here you go:\n```python\ndef fizzbuzz(n):\n    return str(n)\n```"}],
            "usage": {"input_tokens": 7, "output_tokens": 5},
        })

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    gen = AnthropicGenerator(api_key="k", model="m-test", timeout=9)
    out = gen.generate(fizz_spec, feedback="", attempt=1)

    assert seen["url"] == AnthropicGenerator.URL and seen["method"] == "POST"
    assert seen["headers"]["x-api-key"] == "k"
    assert seen["headers"]["anthropic-version"] == "2023-06-01"
    assert seen["timeout"] == 9
    assert seen["body"]["model"] == "m-test"
    assert seen["body"]["messages"][0]["role"] == "user"
    assert "fizzbuzz" in seen["body"]["messages"][0]["content"]
    assert out.source == "def fizzbuzz(n):\n    return str(n)\n"
    assert out.tokens == 12


def test_anthropic_generate_wraps_network_errors(monkeypatch, fizz_spec):
    def boom(req, timeout):
        raise urllib.error.URLError("offline")

    monkeypatch.setattr("urllib.request.urlopen", boom)
    with pytest.raises(GeneratorError, match="API call failed"):
        AnthropicGenerator(api_key="k").generate(fizz_spec, feedback="", attempt=1)


def test_anthropic_build_prompt_includes_feedback(fizz_spec):
    prompt = AnthropicGenerator.build_prompt(fizz_spec, "expected Fizz")
    assert "Your previous attempt failed:\nexpected Fizz" in prompt
    assert "Fix it." in prompt


def test_anthropic_extract_code_falls_back_to_raw_text():
    assert AnthropicGenerator.extract_code("  x = 1  ") == "x = 1\n"


def test_anthropic_extract_code_strips_fence():
    assert AnthropicGenerator.extract_code("```python\nx = 1\n```") == "x = 1\n"


# ---- python -m minifactory


def test_module_entry_point_lists_levels():
    env = {**os.environ, "PYTHONPATH": SRC}
    p = subprocess.run([sys.executable, "-m", "minifactory", "levels"], env=env,
                       capture_output=True, text=True, timeout=30)
    assert p.returncode == 0, p.stderr
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    assert len(lines) == len(list(AutonomyLevel))
    for lv, line in zip(AutonomyLevel, lines):
        assert line.startswith(lv.name)


def test_module_main_runs_in_process(monkeypatch, capsys):
    # Same entry point as the subprocess test, but in-process so coverage sees __main__.
    import runpy
    monkeypatch.setattr(sys, "argv", ["minifactory", "levels"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("minifactory", run_name="__main__", alter_sys=True)
    assert exc.value.code == 0
    assert "L1" in capsys.readouterr().out
