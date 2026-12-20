"""Render every figure in diagrams/src to diagrams/out (svg, png, pdf).

Usage: python diagrams/render_all.py [out_dir]

Figure 12 is rendered from model/assessment.json when it exists, and always
also from model/assessment.example.json.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
ROOT = HERE.parent
sys.path.insert(0, str(SRC))

from _common import OUT, emit  # noqa: E402


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    failures = 0
    for script in sorted(SRC.glob("[0-9][0-9]_*.py")):
        mod = load(script)
        jobs = [(mod.diagram, getattr(mod, "OUTPUT_STEM", script.stem), ())]
        if script.stem.startswith("12_"):
            jobs = []
            real = ROOT / "model" / "assessment.json"
            example = ROOT / "model" / "assessment.example.json"
            if real.exists():
                jobs.append((lambda mod=mod, real=real: mod.diagram(real), "12_assessment", ()))
            jobs.append((lambda mod=mod, example=example: mod.diagram(example), "12_assessment.example", ()))
        for build, stem, _ in jobs:
            try:
                emit(build(), stem, out)
                print(f"ok   {stem}")
            except Exception as exc:  # report and continue
                failures += 1
                print(f"FAIL {stem}: {exc}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
