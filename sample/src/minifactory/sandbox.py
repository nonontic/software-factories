"""Execution Sandbox (C-SANDBOX): run candidate + tests in an isolated subprocess.

Isolation layers: fresh temp dir, `python -I`, scrubbed environment, wall-clock
timeout, and (where the `resource` module exists) CPU/memory/file limits.
This is a teaching sandbox, not a security boundary: use containers/VMs
(C-VMRUN) for hostile code.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

try:
    import resource
except ImportError:  # non-POSIX
    resource = None  # type: ignore[assignment]

RUNNER = ("import sys, unittest; sys.path.insert(0, '.'); "
          "unittest.main(module=sys.argv[1], argv=['unittest', '-v'])")


@dataclass
class SandboxResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False

    @property
    def ok(self) -> bool:
        return self.returncode == 0 and not self.timed_out


def _limits(cpu_seconds: int, memory_bytes: int):
    def apply() -> None:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
        resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10_000_000, 10_000_000))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    return apply


def run_tests(files: dict[str, str], test_module: str = "test_solution",
              timeout: float = 10.0, memory_bytes: int = 1 << 30) -> SandboxResult:
    return run_python(files, ["-c", RUNNER, test_module], timeout, memory_bytes)


def run_python(files: dict[str, str], args: list[str], timeout: float = 10.0,
               memory_bytes: int = 1 << 30) -> SandboxResult:
    with tempfile.TemporaryDirectory(prefix="minifactory-") as tmp:
        for name, body in files.items():
            (Path(tmp) / name).write_text(body, encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONHASHSEED": "0"}
        pre = _limits(max(1, int(timeout) + 1), memory_bytes) if resource else None
        try:
            p = subprocess.run([sys.executable, "-I", *args], cwd=tmp, env=env, text=True,
                               capture_output=True, timeout=timeout, preexec_fn=pre)
            return SandboxResult(p.returncode, p.stdout, p.stderr)
        except subprocess.TimeoutExpired as exc:
            def txt(v): return v.decode() if isinstance(v, bytes) else (v or "")
            return SandboxResult(-9, txt(exc.stdout), txt(exc.stderr), timed_out=True)
