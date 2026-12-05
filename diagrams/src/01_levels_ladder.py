"""Figure 1: the five maturity levels as a staircase."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import GREY, model, run, wrap

OUTPUT_STEM = "01_levels_ladder"
W, H, DX, DY = 600.0, 86.0, 80.0, 100.0


def diagram() -> Diagram:
    levels = model()["levels"]
    n = len(levels)
    with Diagram("Levels ladder", theme="paper") as diag:
        for i, lv in enumerate(levels):
            x, y = 60 + i * DX, 40 + (n - 1 - i) * DY
            label = (
                f"**{lv['id']}  {lv['name']}**\n"
                f"*Human role: {lv['human_role']}*\n"
                + wrap(lv["summary"], 78)
            )
            diag.shape(label, W, H, style=Style(fill=GREY[min(i, 4)], font_size=12)).at(x, y)
        diag.text("increasing autonomy, decreasing human involvement", size=12, italic=True,
                  font="serif").at(60, 40 + n * DY + 6)
        diag.caption("**Figure 1:** The five levels of software-factory maturity; each step "
                     "moves human effort from doing the work toward setting intent", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
