"""Figure 6: the layered verification gate stack."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import by_id, model, run

OUTPUT_STEM = "06_verification_gates"
GATES = [
    ("Smoke", "builds, starts, lints"),
    ("Unit", "locked tests pass"),
    ("Integration", "components agree on contracts"),
    ("System", "end-to-end acceptance"),
    ("Performance", "budgets and regressions"),
    ("Security", "static analysis, secrets, supply chain"),
]
GW, GH, GAP = 300.0, 54.0, 22.0
X = 250.0
TOP = 110.0
LINE = {"width": 1.3}


def diagram() -> Diagram:
    comp = by_id(model()["components"])
    n = len(GATES)
    stack_h = n * GH + (n - 1) * GAP
    with Diagram("Verification gates", theme="paper") as diag:
        intro = diag.shape("**Candidate change**\nfrom the agent sandbox", GW, 50,
                           style=Style(fill="#FFFFFF", font_size=12)).at(X, 30)
        gates = []
        for i, (name, what) in enumerate(GATES):
            gates.append(diag.shape(f"**{i + 1}. {name}**\n{what}", GW, GH,
                                    style=Style(fill="#E9E9E9" if i % 2 else "#F4F4F4",
                                                font_size=12)).at(X, TOP + i * (GH + GAP)))
        intro.anchor("bottom", 0.5) >> diag.edge(**LINE) >> gates[0].anchor("top", 0.5)
        for a, b in zip(gates, gates[1:]):
            a.anchor("bottom", 0.5) >> diag.edge("pass", **LINE) >> b.anchor("top", 0.5)
        lock = diag.shape(f"**{comp['C-TESTLOCK']['name']}**\n\ntests are frozen before generation; "
                          "agents cannot edit them", 190, stack_h,
                          style=Style(fill="#FFFFFF", font_size=12)).at(X - 250, TOP)
        review = diag.shape(f"**{comp['C-REVIEW']['name']}**\n\nseparate context and model; "
                            "reviews the diff against the spec", 190, stack_h,
                            style=Style(fill="#FFFFFF", font_size=12)).at(X + GW + 60, TOP)
        for i, g in enumerate(gates):
            f = (i * (GH + GAP) + GH / 2) / stack_h
            lock.anchor("right", f) >> diag.edge(
                style="dashed", width=0.9, routing="direct") >> g.anchor("left", 0.5)
            review.anchor("left", f) >> diag.edge(
                style="dashed", width=0.9, routing="direct") >> g.anchor("right", 0.5)
        yb = TOP + stack_h + 70
        fb = diag.shape("**Failure feedback**\nreturned to the agents", 190, 54,
                        style=Style(fill="#FFFFFF", font_size=12, dash="6,4")).at(X - 60, yb)
        merge = diag.shape(f"**{comp['C-MERGER']['name']}**\nall gates passed", 190, 54,
                           style=Style(fill="#FFFFFF", font_size=12)).at(X + GW - 130, yb)
        gates[-1].anchor("bottom", 0.25) >> diag.edge("any gate fails", style="dashed", **LINE) >> fb.anchor("top", 0.5)
        gates[-1].anchor("bottom", 0.75) >> diag.edge("all pass", **LINE) >> merge.anchor("top", 0.5)
        diag.caption("**Figure 6:** Layered verification: each gate must pass before the next runs; the "
                     "test lock and independent review apply to every layer", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
