"""Figure 2: reference architecture, nine groups holding all components."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import model, run

OUTPUT_STEM = "02_reference_architecture"
CW, CH, GAP = 200.0, 34.0, 8.0
COLS = 3
PAD_X, PAD_TOP = 22.0, 48.0
COL_PITCH = CW + 2 * PAD_X + 30
BAND_GAP = 36.0


def band_h(n: int) -> float:
    return PAD_TOP + n * (CH + GAP) + 16


def diagram() -> Diagram:
    m = model()
    comps: dict[str, list[dict]] = {}
    for c in m["components"]:
        comps.setdefault(c["group"], []).append(c)
    groups = m["groups"]
    rows = [groups[i:i + COLS] for i in range(0, len(groups), COLS)]
    row_h = [band_h(max(len(comps[g["id"]]) for g in r)) for r in rows]
    with Diagram("Reference architecture", theme="paper") as diag:
        for gi, g in enumerate(groups):
            col, row = gi % COLS, gi // COLS
            x0, y0 = 40 + col * COL_PITCH, 40 + sum(row_h[:row]) + row * BAND_GAP
            with diag.band(f"{g['id']}  {g['name']}", min_width=CW + 2 * PAD_X,
                           min_height=row_h[row]):
                for ci, c in enumerate(comps[g["id"]]):
                    diag.shape(c["name"], CW, CH, style=Style(font_size=12, fill="#F4F4F4")).at(
                        x0 + PAD_X, y0 + PAD_TOP + ci * (CH + GAP))
        n = len(m["components"])
        diag.caption(f"**Figure 2:** Reference architecture: {len(m['groups'])} component groups "
                     f"holding all {n} components", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
