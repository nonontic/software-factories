"""Figure 3: the spec-to-ship pipeline with its layered-gate feedback loop."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import by_id, model, run

OUTPUT_STEM = "03_spec_to_ship_pipeline"
W, H = 150.0, 56.0
PX, PY = 250.0, 150.0
X0, Y0 = 50.0, 110.0
LINE = {"width": 1.3}
FB = {"width": 1.3, "style": "dashed"}


def diagram() -> Diagram:
    comp = by_id(model()["components"])
    nm = lambda cid: f"**{comp[cid]['name']}**"  # noqa: E731
    with Diagram("Spec-to-ship pipeline", theme="paper") as diag:
        def box(cid, col, row, label=None, fill="#F4F4F4"):
            return diag.shape(label or nm(cid), W, H, style=Style(fill=fill, font_size=12),
                              id=cid).at(X0 + col * PX, Y0 + row * PY)

        # Row 0: intent to orchestration, with the planner and test branches in parallel.
        intake = box("C-INTAKE", 0, 0)
        gate = box("C-SPECGATE", 1, 0, nm("C-SPECGATE") + "\n*human approval at L3*")
        planner = diag.shape(nm("C-PLANNER"), W, H, style=Style(fill="#F4F4F4", font_size=12),
                             id="C-PLANNER").at(X0 + 2 * PX, Y0 - 70)
        testsyn = diag.shape(nm("C-TESTSYN"), W, H, style=Style(fill="#F4F4F4", font_size=12),
                             id="C-TESTSYN").at(X0 + 2 * PX, Y0 + 70)
        lock = diag.shape(nm("C-TESTLOCK"), W, H, style=Style(fill="#E9E9E9", font_size=12),
                          id="C-TESTLOCK").at(X0 + 3 * PX, Y0 + 70)
        orch = diag.shape(nm("C-ORCH"), W, H, style=Style(fill="#F4F4F4", font_size=12),
                          id="C-ORCH").at(X0 + 4 * PX + 90, Y0)

        # Row 1 (right to left): agents in a sandbox, gates, merge, CI, package.
        sandbox = diag.shape("", 190, 120,
                             style=Style(fill="#FFFFFF", dash="6,4"),
                             id="C-SANDBOX").at(X0 + 4 * PX + 90 - 20, Y0 + PY - 32)
        diag.shape(f"**{comp['C-SANDBOX']['name']}**", 170, 24,
                   style=Style(fill="none", stroke_width=0, font_size=12)).inside(
            sandbox, "top_center", 0, 6)
        agents = diag.shape(nm("C-AGENT"), W, H, style=Style(fill="#F4F4F4", font_size=12),
                            id="C-AGENT").inside(sandbox, "bottom_center", 0, -14)
        gates = box("C-GATES", 3, 1, nm("C-GATES") + "\nsmoke to security", "#E9E9E9")
        gates.at(X0 + 3 * PX, Y0 + PY + 50)
        merger = box("C-MERGER", 2, 1)
        merger.at(X0 + 2 * PX, Y0 + PY + 50)
        ci = box("C-CI", 1, 1)
        ci.at(X0 + 1 * PX, Y0 + PY + 50)
        pack = box("C-PACKAGER", 0, 1)
        pack.at(X0, Y0 + PY + 50)

        # Row 2: deploy and telemetry.
        deploy = box("C-DEPLOY", 0, 2)
        deploy.at(X0, Y0 + 2 * PY + 60)
        tele = box("C-TELEMETRY", 1, 2)
        tele.at(X0 + PX, Y0 + 2 * PY + 60)

        intake.anchor("right", 0.5) >> diag.edge(**LINE) >> gate.anchor("left", 0.5)
        gate.anchor("right", 0.5) >> diag.edge(**LINE) >> planner.anchor("left", 0.5)
        gate.anchor("right", 0.5) >> diag.edge(**LINE) >> testsyn.anchor("left", 0.5)
        testsyn.anchor("right", 0.5) >> diag.edge("locks tests", **LINE) >> lock.anchor("left", 0.5)
        planner.anchor("right", 0.5) >> diag.edge(**LINE) >> orch.anchor("left", 0.3)
        lock.anchor("right", 0.5) >> diag.edge(**LINE) >> orch.anchor("left", 0.8)
        orch.anchor("bottom", 0.5) >> diag.edge(**LINE) >> sandbox.anchor("top", 0.5)
        sandbox.anchor("left", 0.407) >> diag.edge("candidate", routing="direct", **LINE) >> gates.anchor("right", 0.3)
        gates.anchor("right", 0.7) >> diag.edge("fail: feedback", routing="direct", **FB) >> sandbox.anchor("left", 0.593)
        lock.anchor("bottom", 0.5) >> diag.edge("checked against", **FB) >> gates.anchor("top", 0.5)
        gates.anchor("left", 0.5) >> diag.edge("pass", **LINE) >> merger.anchor("right", 0.5)
        merger.anchor("left", 0.5) >> diag.edge(**LINE) >> ci.anchor("right", 0.5)
        ci.anchor("left", 0.5) >> diag.edge(**LINE) >> pack.anchor("right", 0.5)
        pack.anchor("bottom", 0.5) >> diag.edge(**LINE) >> deploy.anchor("top", 0.5)
        deploy.anchor("right", 0.5) >> diag.edge(**LINE) >> tele.anchor("left", 0.5)

        diag.text("*Telemetry feeds the self-evolution loop (Figure 8).*", size=12, font="serif").at(
            X0 + 2 * PX - 10, Y0 + 2 * PY + 60 + H / 2, anchor="left_center")
        diag.caption("**Figure 3:** Spec-to-ship pipeline; the planner and test synthesizer run in "
                     "parallel, and gate failures loop back to the agents", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
