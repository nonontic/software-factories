"""Figure 11: human involvement by factory stage and level."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import model, run

OUTPUT_STEM = "11_human_involvement"
STAGES = ["spec", "plan", "generate", "verify", "merge", "release", "deploy", "evolve"]
# H = human does it, A = human approves, E = human only on exception, - = none
MATRIX = {
    "spec":     "H H A E -",
    "plan":     "H H - - -",
    "generate": "H - - - -",
    "verify":   "H H - E -",
    "merge":    "H H A - -",
    "release":  "H H A E -",
    "deploy":   "H H - E -",
    "evolve":   "H H A A -",
}
FILL = {"H": "#C8C8C8", "A": "#E2E2E2", "E": "#F2F2F2", "-": "#FFFFFF"}
CW, CH, RW = 120.0, 44.0, 120.0
X0, Y0 = 40.0, 40.0
HEAD_H = 56.0


def diagram() -> Diagram:
    levels = model()["levels"]
    with Diagram("Human involvement", theme="paper") as diag:
        for j, lv in enumerate(levels):
            diag.shape(f"**{lv['id']}**\n{lv['name']}\n*{lv['human_role']}*", CW, HEAD_H + 14,
                       style=Style(fill="#FFFFFF", stroke_width=0, font_size=11)).at(
                X0 + RW + j * CW, Y0)
        for i, stage in enumerate(STAGES):
            y = Y0 + HEAD_H + 20 + i * CH
            diag.shape(f"**{stage}**", RW, CH, style=Style(fill="#FFFFFF", stroke_width=0, font_size=13)).at(X0, y)
            for j, v in enumerate(MATRIX[stage].split()):
                diag.shape("—" if v == "-" else f"**{v}**", CW, CH,
                           style=Style(fill=FILL[v], font_size=15)).at(X0 + RW + j * CW, y)
        yl = Y0 + HEAD_H + 20 + len(STAGES) * CH + 24
        diag.text("**H** human does the work    **A** human approves    **E** human only on exception    "
                  "**—** no human involvement", size=12).at(X0, yl)
        diag.text("*At L5 humans set the charter and keep the ability to halt the factory (kill switch).*",
                  size=12, font="serif").at(X0, yl + 28)
        diag.caption("**Figure 11:** Human involvement by factory stage and maturity level", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
