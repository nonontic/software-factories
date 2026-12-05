"""Figure 10: property-graph schema, ER style."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import model, run

OUTPUT_STEM = "10_graph_schema"
W = 240.0
PX, PY = 360.0, 200.0
X0, Y0 = 40.0, 110.0
LINE = {"width": 1.3}
CORE = {"Group", "Component", "Level"}
PROPOSED = {"Spec", "Task", "Run", "Artifact", "Gate"}

# Node label -> (grid column, grid row, property keys). Core keys mirror the verified
# graph/model.cypher (Group, Component, Level); the runtime extension keys are proposals.
NODES = {
    "Group": (0, 0, ["id", "name", "purpose"]),
    "Component": (1, 0, ["id", "name", "description"]),
    "Level": (2, 0, ["id", "name", "humanRole", "summary"]),
    "Spec": (0, 1, ["id", "title", "ambiguity", "status"]),
    "Task": (1, 1, ["id", "title", "verify_cmd", "state"]),
    "Run": (2, 1, ["id", "started", "tokens", "outcome"]),
    "Artifact": (1, 2, ["id", "kind", "digest"]),
    "Gate": (2, 2, ["id", "layer", "result"]),
}


def diagram() -> Diagram:
    m = model()
    n_types = len({r["type"] for r in m["relationships"]})
    with Diagram("Graph schema", theme="paper") as diag:
        nodes = {}
        for label, (c, r, props) in NODES.items():
            body = f"**:{label}**\n" + "\n".join(props)
            style = Style(fill="#F4F4F4" if label in CORE else "#FFFFFF", font_size=12,
                          dash=None if label in CORE else "6,4")
            nodes[label] = diag.shape(body, W, 36 + 18 * len(props), style=style).at(
                X0 + c * PX, Y0 + r * PY)

        def rel(a, b, name, sa="right", sb="left", fa=0.5, fb=0.5):
            nodes[a].anchor(sa, fa) >> diag.edge(name, **LINE) >> nodes[b].anchor(sb, fb)

        rel("Component", "Group", "MEMBER_OF", "left", "right")
        rel("Spec", "Task", "DECOMPOSES_INTO")
        rel("Task", "Run", "EXECUTED_AS")
        rel("Run", "Gate", "CHECKED_BY", "bottom", "top")
        rel("Run", "Artifact", "PRODUCES", "bottom", "right", 0.2, 0.5)
        rel("Gate", "Artifact", "VALIDATES", "left", "right", 0.5, 0.5)
        rel("Run", "Component", "EXECUTED_BY", "top", "right", 0.2, 0.8)
        rel("Spec", "Group", "SCOPED_TO", "top", "bottom", 0.5, 0.5)
        # Self-loops on the core row: NEXT_LEVEL on Level, the typed Component-to-Component edges.
        for label, text in (("Level", "**NEXT_LEVEL** Level to Level, L1 to L5"),
                            ("Component", f"**{n_types} typed relationships** (FEEDS, INVOKES, ...)")):
            c = NODES[label][0]
            cx, cy = X0 + c * PX, Y0
            diag.connect(nodes[label].anchor("top", 0.3), nodes[label].anchor("top", 0.7),
                         routing="spline", via=[(cx + 60, cy - 28), (cx + W / 2, cy - 42), (cx + W - 60, cy - 28)],
                         **LINE)
            diag.text(text, size=11, align="center").at(cx + W / 2, cy - 48, anchor="bottom_center")
        diag.text("**core model (verified in Neo4j)**", size=12, align="left").at(X0, Y0 - 80, anchor="left_center")
        diag.text("Dashed boxes: **runtime extension (proposed)**, not yet in graph/model.cypher",
                  size=11, align="left").at(X0, Y0 + 3 * PY - 40, anchor="left_center")
        diag.caption("**Figure 10:** Property-graph schema: verified core model (Group, Component, Level) "
                     "and proposed runtime extension, joined by typed relationships", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
