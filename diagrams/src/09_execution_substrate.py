"""Figure 9: what runs where on the execution substrate (generic roles only)."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import by_id, model, run, wrap

OUTPUT_STEM = "09_execution_substrate"
ORDER = ["C-MODELHOST", "C-WORKSTN", "C-BUILDNODE", "C-VMRUN"]
CW, CH = 230.0, 44.0
PITCH = 360.0
PAD = 22.0
LINE = {"width": 1.3}


def diagram() -> Diagram:
    m = model()
    comp = by_id(m["components"])
    hosted: dict[str, list[str]] = {}
    for r in m["relationships"]:
        if r["type"] == "RUNS_ON":
            hosted.setdefault(r["to"], []).append(r["from"])
    with Diagram("Execution substrate", theme="paper") as diag:
        first: dict[str, object] = {}
        for col, sid in enumerate(ORDER):
            x0, y0 = 40 + col * PITCH, 40
            with diag.band(comp[sid]["name"], min_width=CW + 2 * PAD, min_height=260):
                diag.shape(wrap(comp[sid]["description"], 30), CW, 90,
                           style=Style(fill="none", stroke_width=0, font_size=11)
                           ).at(x0 + PAD, y0 + 40)
                diag.shape("runs here:", CW, 22, style=Style(fill="none", stroke_width=0, font_size=11)
                           ).at(x0 + PAD, y0 + 140)
                for k, src in enumerate(hosted.get(sid, [])):
                    b = diag.shape(comp[src]["name"], CW, CH, style=Style(fill="#F4F4F4", font_size=12)
                                   ).at(x0 + PAD, y0 + 170 + k * (CH + 14))
                    first.setdefault(sid, b)
        hosts = first
        hosts["C-WORKSTN"].anchor("left", 0.5) >> diag.edge("inference requests", **LINE) >> hosts["C-MODELHOST"].anchor("right", 0.5)
        hosts["C-WORKSTN"].anchor("right", 0.5) >> diag.edge("remote builds and tests", **LINE) >> hosts["C-BUILDNODE"].anchor("left", 0.5)
        hosts["C-BUILDNODE"].anchor("right", 0.5) >> diag.edge("clean-room jobs", **LINE) >> hosts["C-VMRUN"].anchor("left", 0.5)
        diag.caption("**Figure 9:** Execution substrate: four generic roles and the components that run on "
                     "each (derived from the RUNS_ON relationships)", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
