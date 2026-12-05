"""Figure 12: assessed level per component group, current versus target.

Reads model/assessment.json. Pass another path as the first argument to
render a different file (for example model/assessment.example.json).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from diagrams_as_code import Diagram, Style

from _common import MODEL, OUT, ROOT, emit, model

OUTPUT_STEM = "12_assessment"
DEFAULT = ROOT / "model" / "assessment.json"
LABEL_W, X_SCALE = 250.0, 130.0  # px per level
BAR_H, ROW_H = 14.0, 52.0


def load(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"error: assessment data not found: {path.name}. Produce model/assessment.json "
                         "(see .planning/PLAN.md) or pass an example file such as "
                         "model/assessment.example.json.")
    return json.loads(path.read_text(encoding="utf-8"))


def diagram(path: Path | str = DEFAULT) -> Diagram:
    m = model()
    data = load(Path(path))
    names = {g["id"]: g["name"] for g in m["groups"]}
    levels = m["levels"]
    rows = data["per_group"]
    x0, y0 = 40 + LABEL_W, 90.0
    height = len(rows) * ROW_H
    with Diagram("Assessment by group", theme="paper") as diag:
        for lv in levels:
            n = int(lv["id"][1:])
            x = x0 + (n - 1) * X_SCALE
            diag.polyline([(x, y0 - 8), (x, y0 + height)], style=Style(stroke_width=0.6, dash="4,3"))
            diag.text(f"**{lv['id']}**\n{lv['name']}", size=11, align="center").at(x, y0 - 14, anchor="bottom_center")
        for i, row in enumerate(rows):
            y = y0 + i * ROW_H + 8
            diag.text(f"{names.get(row['group'], row['group'])}", size=12, align="right").at(
                x0 - 120 - 14, y + BAR_H, anchor="right_center")
            cur = float(row["level"])
            tgt = float(row.get("target", 5))
            diag.shape("", (tgt - 1) * X_SCALE, BAR_H,
                       style=Style(fill="none", dash="4,3", stroke_width=1)).at(x0, y)
            diag.shape(f"{cur:.1f}", max((cur - 1) * X_SCALE, 28), BAR_H + 2,
                       style=Style(fill="#BDBDBD", font_size=10)).at(x0, y + BAR_H + 4)
        yb = y0 + height + 16
        diag.text(f"**Overall level: {float(data['overall_level']):.1f}**    solid grey: current    "
                  "dashed outline: target", size=12).at(40, yb)
        diag.caption("**Figure 12:** Assessed maturity per component group, current versus target level",
                     small_caps=True)
    return diag


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    diag = diagram(path)
    stem = OUTPUT_STEM if path == DEFAULT else "12_assessment." + path.stem.split(".", 1)[-1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT
    for p in emit(diag, stem, out).values():
        print(f"wrote {p.name}")


if __name__ == "__main__":
    main()
