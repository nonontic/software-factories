"""Figure 12: stage autonomy (integer) and group maturity profile (fractional, rater range, targets).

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
MANDATORY = ["intent-spec", "planning", "generation", "verification", "merge", "release-deploy"]
STAGE_NAMES = {"intent-spec": "Intent and spec", "planning": "Planning", "generation": "Generation",
               "verification": "Verification", "merge": "Merge", "release-deploy": "Release and deploy"}
LBL, ROW_H, BAR_H = 150.0, 38.0, 16.0
S_X, S_SCALE = 40 + LBL, 60.0          # stage panel: 0..5 levels
G_X, G_SCALE = 640 + LBL, 75.0         # group panel: 1..5 scores
Y0 = 110.0


def load(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"error: assessment data not found: {path.name}. Run scripts/consolidate_assessment.py "
                         "or pass an example file such as model/assessment.example.json.")
    return json.loads(path.read_text(encoding="utf-8"))


def diagram(path: Path | str = DEFAULT) -> Diagram:
    m = model()
    data = load(Path(path))
    names = {g["id"]: g["name"] for g in m["groups"]}
    targets = data["targets"]["per_group"]
    stages = {s["stage"]: s for s in data["stages"]}
    op = int(data["operational_autonomy"]["level"])
    profile = data["maturity_profile"]
    line = Style(stroke_width=0.6, dash="4,3")
    with Diagram("Assessment: stage autonomy and group maturity", theme="paper") as diag:
        # Left panel: integer stage autonomy
        diag.text("**Stage autonomy** (integer, median of raters)", size=13).at(40, 40)
        hs = len(MANDATORY) * ROW_H
        for n in range(0, 6):
            x = S_X + n * S_SCALE
            diag.polyline([(x, Y0 - 8), (x, Y0 + hs)], style=line)
            diag.text(f"L{n}" if n else "0", size=11, align="center").at(x, Y0 - 14, anchor="bottom_center")
        for i, sid in enumerate(MANDATORY):
            y = Y0 + i * ROW_H + 8
            lv = int(stages[sid]["level"])
            diag.text(STAGE_NAMES[sid], size=12, align="right").at(S_X - 10, y + BAR_H / 2, anchor="right_center")
            diag.shape(str(lv), max(lv * S_SCALE, 24), BAR_H,
                       style=Style(fill="#BDBDBD", font_size=11)).at(S_X, y)
        xm = S_X + op * S_SCALE
        diag.polyline([(xm, Y0 - 4), (xm, Y0 + hs + 6)], style=Style(stroke_width=1.8))
        diag.text(f"**Operational level = {op}** (minimum over stages)", size=12).at(S_X, Y0 + hs + 22)
        # Right panel: group maturity profile
        diag.text("**Group maturity profile** (median; whiskers = rater min to max; diamond = target)",
                  size=13).at(640, 40)
        hg = len(profile) * 30.0
        for n in range(1, 6):
            x = G_X + (n - 1) * G_SCALE
            diag.polyline([(x, Y0 - 8), (x, Y0 + hg)], style=line)
            diag.text(f"L{n}", size=11, align="center").at(x, Y0 - 14, anchor="bottom_center")
        for i, row in enumerate(profile):
            y = Y0 + i * 30.0 + 6
            sc = float(row["score"])
            diag.text(names.get(row["group"], row["group"]), size=12, align="right").at(
                G_X - 10, y + 7, anchor="right_center")
            diag.shape(f"{sc:.1f}", max((sc - 1) * G_SCALE, 28), 14,
                       style=Style(fill="#D3D3D3", font_size=10)).at(G_X, y)
            lo, hi = G_X + (float(row["min"]) - 1) * G_SCALE, G_X + (float(row["max"]) - 1) * G_SCALE
            ym = y + 7
            diag.polyline([(lo, ym), (hi, ym)], style=Style(stroke_width=1.4))
            for xe in (lo, hi):
                diag.polyline([(xe, ym - 5), (xe, ym + 5)], style=Style(stroke_width=1.4))
            xt = G_X + (float(targets.get(row["group"], 5)) - 1) * G_SCALE
            diag.polyline([(xt, ym - 6), (xt + 6, ym), (xt, ym + 6), (xt - 6, ym), (xt, ym - 6)],
                          style=Style(stroke_width=1.2))
        yb = Y0 + max(hs, hg) + 52
        diag.text(f"Maturity mean {float(data['maturity_mean']['value']):.2f} is a statistic, "
                  "not an autonomy level.", size=12).at(40, yb)
        diag.caption("**Figure 12:** Operational autonomy by stage (left) and component maturity profile with "
                     "rater range and targets (right)", small_caps=True)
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
