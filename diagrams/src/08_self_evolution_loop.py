"""Figure 8: the guarded self-evolution loop."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import by_id, model, run

OUTPUT_STEM = "08_self_evolution_loop"
W, H = 170.0, 60.0
LINE = {"width": 1.3}


def diagram() -> Diagram:
    comp = by_id(model()["components"])
    nm = lambda cid, extra="": f"**{comp[cid]['name']}**" + extra  # noqa: E731
    sty = lambda f="#F4F4F4": Style(fill=f, font_size=12)  # noqa: E731
    with Diagram("Self-evolution loop", theme="paper") as diag:
        tele = diag.shape(nm("C-TELEMETRY", "\nruns, failures, costs"), W, H, style=sty()).at(40, 150)
        evo = diag.shape(nm("C-EVOLVE", "\nproposes changes"), W, H, style=sty()).at(300, 150)
        guard = diag.shape(nm("C-SELFGUARD", "\napprove or reject"), W, H, style=sty("#E9E9E9")).at(560, 150)
        targets = [diag.shape(nm(c), W, 44, style=sty("#FFFFFF")).at(830, 40 + i * 110)
                   for i, c in enumerate(["C-SKILLS", "C-STANDARDS", "C-ONTO"])]
        gates = diag.shape(nm("C-GATES", "\nre-verify the factory"), W, H, style=sty("#E9E9E9")).at(1080, 150)
        tele.anchor("right", 0.5) >> diag.edge(**LINE) >> evo.anchor("left", 0.5)
        evo.anchor("right", 0.5) >> diag.edge("change set", **LINE) >> guard.anchor("left", 0.5)
        diag.fan_out(guard.anchor("right", 0.5), [t.anchor("left", 0.5) for t in targets], trunk=35, **LINE)
        diag.fan_in([t.anchor("right", 0.5) for t in targets], gates.anchor("left", 0.5), trunk=35, **LINE)
        diag.text("approved\nupdates", size=11, padding=2).at(830 - 35, 150 + H / 2 - 10, anchor="bottom_center")
        gates.anchor("bottom", 0.5) >> diag.edge("results flow back as new evidence", **LINE, via=[(1165, 330), (125, 330)]) >> tele.anchor("bottom", 0.5)
        diag.text("*rejected changes are\nlogged, never applied*", size=11,
                  font="serif").at(560 + W / 2 - 40, 150 + H + 12, anchor="top_center")
        diag.caption("**Figure 8:** Self-evolution loop: telemetry drives proposals for skills, standards "
                     "and ontology, which the guard and the gates must clear", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
