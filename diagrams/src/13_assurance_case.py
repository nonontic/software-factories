"""Figure 13: a GSN-style assurance case for a level claim."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import run, wrap

OUTPUT_STEM = "13_assurance_case"
LINE = {"width": 1.2}
FS = 11
BOX = Style(fill="#FFFFFF", font_size=FS)
SHADE = Style(fill="#F4F4F4", font_size=FS)
ROUND = Style(fill="#FFFFFF", font_size=FS, radius=16)
DASH = Style(fill="#FFFFFF", font_size=FS, radius=22, dash="6,4")

STAGES = [
    ("G1", "Intent and spec", "specifications meet the level's rule"),
    ("G2", "Planning", "plans meet the level's rule"),
    ("G3", "Generation", "generation stays inside the envelope"),
    ("G4", "Verification", "gates discriminate good from bad"),
    ("G5", "Merge", "merge policy meets the level's rule"),
    ("G6", "Release", "release meets the level's rule"),
]
EVIDENCE = [
    ("Sn1", "Test-lock manifest", "hash of each locked test, set before generation"),
    ("Sn2", "Oracle provenance", "each test traced to a criterion"),
    ("Sn3", "Mutation score", "changed lines, non-equivalent mutants"),
    ("Sn4", "False-pass upper bound", "seeded defects, per category, with interval"),
    ("Sn5", "Independent review record", "kind of independence, joint miss rate"),
]
SW, SH, SGAP, SX, SY = 160.0, 78.0, 16.0, 40.0, 250.0


def parallelogram(diag, label, w, h, x, y, skew=18.0):
    pts = [(x + skew, y), (x + w, y), (x + w - skew, y + h), (x, y + h)]
    return diag.polygon(pts, label, style=SHADE, font_size=FS)


def diagram() -> Diagram:
    with Diagram("Assurance case", theme="paper") as diag:
        top = diag.shape("**G0**\nFactory operates at Level N for domain D", 360, 64,
                         style=BOX).at(380, 20)
        for i, (name, txt) in enumerate([
                ("C1", "Charter (sealed)"), ("C2", "Policy and prohibitions"),
                ("C3", "Rubric and thresholds")]):
            c = diag.shape(f"**{name}**  {txt}", 210, 32, style=ROUND).at(830, 12 + i * 42)
            top.anchor("right", 0.2 + 0.3 * i) >> diag.edge(**LINE) >> c.anchor("left", 0.5)
        s0 = parallelogram(diag, "**S0**  argue over each mandatory stage\n(weakest-gate rule)",
                           340, 54, 390, 130)
        top.anchor("bottom", 0.5) >> diag.edge(**LINE) >> s0.anchor("top", 0.5)

        goals = []
        for i, (gid, name, txt) in enumerate(STAGES):
            x = SX + i * (SW + SGAP)
            g = diag.shape(f"**{gid}  {name}**\n{txt}", SW, SH, style=BOX).at(x, SY)
            goals.append(g)
            s0.anchor("bottom", 0.5) >> diag.edge(**LINE) >> g.anchor("top", 0.5)

        # Pending adjudication under intent/spec
        a1 = diag.shape("**A1**  raters agree\n(pending adjudication)", SW, 50, style=DASH
                        ).at(SX, SY + SH + 50)
        goals[0].anchor("bottom", 0.5) >> diag.edge(style="dashed", **LINE) >> a1.anchor("top", 0.5)

        # Undeveloped marker under release
        ud = diag.shape("", 28, 28, kind="diamond", style=BOX).at(
            SX + 5 * (SW + SGAP) + SW / 2 - 14, SY + SH + 40)
        goals[5].anchor("bottom", 0.5) >> diag.edge(**LINE) >> ud.anchor("top", 0.5)
        diag.text("undeveloped", size=FS, italic=True).at(SX + 5 * (SW + SGAP) + 38, SY + SH + 72)

        # Verification subtree
        vx = SX + 3 * (SW + SGAP) + SW / 2
        s1 = parallelogram(diag, "**S1**  argue integrity, validity,\nindependence, false-pass bound",
                           340, 54, vx - 170, 410)
        goals[3].anchor("bottom", 0.5) >> diag.edge(**LINE) >> s1.anchor("top", 0.5)
        cw = 70.0
        step = 190.0
        cx0 = vx - 2 * step
        for i, (sid, name, note) in enumerate(EVIDENCE):
            cx = cx0 + i * step
            c = diag.shape(f"**{sid}**", cw, cw, style=Style(fill="#FFFFFF", font_size=FS, radius=cw / 2)
                           ).at(cx - cw / 2, 520)
            s1.anchor("bottom", 0.5) >> diag.edge(**LINE) >> c.anchor("top", 0.5)
            diag.text(f"**{name}**\n" + wrap(note, 24), size=FS).at(
                cx - 80, 520 + cw + 8)
        diag.text("Each solution is a query over the factory ledger, re-evaluated every round.",
                  size=FS, italic=True, font="serif").at(SX, 668)

        # Legend
        ly = 725
        diag.text("**Legend**", size=12).at(SX, ly)
        diag.shape("Goal", 90, 34, style=BOX).at(SX + 70, ly - 8)
        parallelogram(diag, "Strategy", 110, 34, SX + 180, ly - 8)
        diag.shape("Sn", 40, 40, style=Style(fill="#FFFFFF", font_size=FS, radius=20)).at(SX + 320, ly - 11)
        diag.text("Solution (evidence)", size=FS).at(SX + 366, ly + 2)
        diag.shape("Context", 90, 34, style=ROUND).at(SX + 510, ly - 8)
        diag.shape("Assumption", 100, 34, style=Style(fill="#FFFFFF", font_size=FS, radius=17, dash="6,4")
                   ).at(SX + 620, ly - 8)
        diag.shape("", 22, 22, kind="diamond", style=BOX).at(SX + 750, ly - 2)
        diag.text("Undeveloped", size=FS).at(SX + 780, ly + 2)
        diag.caption("**Figure 13:** Assurance case for a level claim in Goal Structuring Notation; every "
                     "mandatory stage is argued, and the weakest stage bounds the claim", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
