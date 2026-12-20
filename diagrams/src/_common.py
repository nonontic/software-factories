"""Shared helpers for the figure scripts (not a figure itself)."""
from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

from diagrams_as_code.output import render_all

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "model" / "components.json"
OUT = ROOT / "diagrams" / "out"

GREY = ("#FFFFFF", "#F4F4F4", "#E9E9E9", "#DEDEDE", "#D3D3D3")


def model() -> dict:
    """Load the canonical component model."""
    return json.loads(MODEL.read_text(encoding="utf-8"))


def by_id(items: list[dict]) -> dict[str, dict]:
    return {i["id"]: i for i in items}


def wrap(text: str, width: int) -> str:
    return "\n".join(textwrap.wrap(text, width))


def emit(diag, stem: str, out_dir: Path | str = OUT) -> dict[str, Path]:
    """Write svg, png and pdf (no BOM readme) for ``diag``."""
    return render_all(diag, out_dir, stem, formats=("svg", "png", "pdf"))


def run(build, stem: str) -> None:
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    for _fmt, path in emit(build(), stem, dest).items():
        print(f"wrote {path.name}")
