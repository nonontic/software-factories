"""Figure 14: staged path from Level 3 to Level 4 to Level 5."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import run, wrap

OUTPUT_STEM = "14_staged_path"
FS = 11
LINE = {"width": 1.3}
W, H, GAP = 168.0, 270.0, 58.0
X0, Y0 = 40.0, 70.0
STAGES = [
    ("Stage 0", "Instrumented L3", False, "Humans approve merges and releases; the factory records everything.",
     "Exit: complete ledger for one round; seeded-defect harness per category; human baseline measured."),
    ("Stage 1", "Shadow L4", True, "Merge policy decides every change; humans still decide.",
     "Exit: false-pass upper bound at most 10% per category; 300 shadow decisions; all seeded must-escalate items escalated."),
    ("Stage 2", "L4 in one domain", False, "Policy merges below threshold; humans handle escalations.",
     "Entry: rollback and kill-switch drills passed. Operating: escape test accepts; intervention at most 20%."),
    ("Stage 3", "L4 widened", False, "Repeat for further domains, lowest risk first.",
     "Exit: false-pass bound at most 2%; escape bound at most 1%; six rounds without demotion."),
    ("Stage 4", "Shadow L5", True, "Factory derives specs and runs governed self-evolution; humans sample retrospectively.",
     "Exit: spec agreement lower bound at least 80%; ambiguous specs all escalated; three evolution cycles."),
    ("Stage 5", "L5 operated", False, "Humans hold governance only: charter, policy, validation, halt right.",
     "Operating: all earlier indicators re-evaluated every round, automatic demotion."),
]
ROUNDS = ["1+ round", "2-3 rounds", "1-2 rounds", "2-3 rounds", "3+ cycles"]
FILL = ["#F4F4F4", "#FFFFFF", "#E9E9E9", "#DEDEDE", "#FFFFFF", "#D3D3D3"]
BANDS = [("Level 3", 0, 0), ("Level 4", 1, 3), ("Level 5", 4, 5)]


def diagram() -> Diagram:
    with Diagram("Staged path", theme="paper") as diag:
        def xs(i):
            return X0 + i * (W + GAP)

        for name, a, b in BANDS:
            x1, x2 = xs(a), xs(b) + W
            diag.text(f"**{name}**", size=13).at((x1 + x2) / 2 - 24, Y0 - 52)
            diag.polyline([(x1, Y0 - 24), (x2, Y0 - 24)], style=Style(stroke_width=1.2))
        boxes = []
        for i, (sid, name, shadow, what, crit) in enumerate(STAGES):
            style = Style(fill=FILL[i], font_size=FS, dash="6,4" if shadow else None,
                          stroke_width=1.8 if shadow else None)
            tag = "**SHADOW MODE**\n\n" if shadow else ""
            crit_i = "\n".join(f"*{ln}*" for ln in wrap(crit, 27).split("\n"))
            label = f"**{sid}: {name}**\n{tag}\n{wrap(what, 25)}\n\n{crit_i}"
            b = diag.shape(label, W, H, style=style).at(xs(i), Y0)
            boxes.append(b)
        for i, r in enumerate(ROUNDS):
            boxes[i].anchor("right", 0.4) >> diag.edge(r, **LINE) >> boxes[i + 1].anchor("left", 0.4)
        yd = Y0 + H + 40
        for i in range(1, 6):
            xa, xb = xs(i) + 0.3 * W, xs(i - 1) + 0.7 * W
            yv = Y0 + H + 26
            boxes[i].anchor("bottom", 0.3) >> diag.edge(
                "demote" if i == 3 else "", style="dashed", width=1.0, routing="orthogonal",
                via=[(xa, yv), (xb, yv)]) >> boxes[i - 1].anchor("bottom", 0.7)
        diag.text("Dashed arrows: automatic demotion by one stage when a threshold is breached; "
                  "promotion needs a human-signed update to the assurance case.", size=FS, italic=True,
                  font="serif").at(X0, yd + 60)
        diag.text("Shadow mode (dashed outline): the factory performs the human function in parallel for at least "
                  "one round and its decisions are compared with the human's, before the function is removed.",
                  size=FS, italic=True, font="serif").at(X0, yd + 108)
        diag.text("All thresholds are proposed thresholds, set per domain before each round and recorded in the "
                  "sealed constitution.", size=FS, italic=True, font="serif").at(X0, yd + 84)
        diag.caption("**Figure 14:** Staged path from Level 3 to Level 5: factory-run rounds between stages, "
                     "shadow mode before each human function is removed, and automatic demotion", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
