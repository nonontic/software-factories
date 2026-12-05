"""Figure 7: nested safety containment around an agent."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import by_id, model, run

OUTPUT_STEM = "07_safety_envelope"
LINE = {"width": 1.3}


def diagram() -> Diagram:
    comp = by_id(model()["components"])
    nm = lambda cid: comp[cid]["name"]  # noqa: E731
    with Diagram("Safety envelope", theme="paper") as diag:
        kill = diag.shape(f"**{nm('C-KILL')}**: halts the orchestrator and every agent on demand",
                          760, 44, style=Style(fill="#E9E9E9", font_size=12)).at(40, 30)
        policy = diag.shape("", 760, 440, style=Style(fill="#FFFFFF")).at(40, 130)
        budget = diag.shape("", 680, 330, style=Style(fill="#F9F9F9")).inside(policy, "bottom_center", 0, -20)
        sandbox = diag.shape("", 600, 215, style=Style(fill="#F1F1F1", dash="6,4")).inside(
            budget, "bottom_center", 0, -20)
        agent = diag.shape(f"**{nm('C-AGENT')}**\ngenerates and edits code", 300, 64,
                           style=Style(fill="#E4E4E4", font_size=13)).inside(sandbox, "bottom_center", 0, -24)
        for panel, text, w in [
            (policy, f"**{nm('C-POLICY')}**  (outermost: what any actor may do)", 600),
            (budget, f"**{nm('C-BUDGET')}**  (tokens, time, cost, concurrency)", 560),
            (sandbox, f"**{nm('C-SANDBOX')}**  (filesystem, network, process isolation)", 540),
        ]:
            diag.shape(text, w, 24, style=Style(fill="none", stroke_width=0, font_size=12)).inside(
                panel, "top_center", 0, 8)
        guard = diag.shape(f"**{nm('C-SELFGUARD')}**: blocks edits to policy, gates, kill switch and itself",
                           760, 44, style=Style(fill="#E9E9E9", font_size=12)).at(40, 630)
        for x in (200, 420, 640):
            diag.connect((x, 74), (x, 130), routing="direct", **LINE)
            diag.connect((x, 630), (x, 570), routing="direct", **LINE)
        diag.text("spans every layer", size=11, italic=True, font="serif").at(810, 52, anchor="left_center")
        diag.text("spans every layer", size=11, italic=True, font="serif").at(810, 652, anchor="left_center")
        diag.caption("**Figure 7:** Nested containment: policy contains budget contains sandbox contains "
                     "agent; the kill switch and self-modification guard span all layers", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
