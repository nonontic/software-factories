"""Figure 4: relationship graph of every component, with typed edges."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import model, run

OUTPUT_STEM = "04_component_graph"
CW, CH, GAP = 170.0, 30.0, 14.0
PAD_X, PAD_TOP = 20.0, 46.0
CHANNEL = 230.0
FILL = {g: f for g, f in zip(["G-INT","G-PLN","G-GEN","G-VER","G-SAF","G-REL","G-KNW","G-GOV","G-SUB"], ["#FFFFFF","#F4F4F4","#E9E9E9"]*3)}
ORDER = ["G-INT", "G-PLN", "G-GEN", "G-KNW", "G-VER", "G-SAF", "G-GOV", "G-REL", "G-SUB"]


def diagram() -> Diagram:
    m = model()
    groups = {g["id"]: g for g in m["groups"]}
    comps: dict[str, list[dict]] = {}
    for c in m["components"]:
        comps.setdefault(c["group"], []).append(c)
    with Diagram("Component graph", theme="paper", layout="auto", direction="TB", rank_gap=120, node_gap=100) as diag:
        nodes = {}
        for c in m["components"]:
            code = c["group"].split("-")[1]
            nodes[c["id"]] = diag.shape(
                f"**{c['name']}**\n*{code}*", CW, 40, style=Style(font_size=11, fill=FILL[c["group"]]), id=c["id"])
        for r in m["relationships"]:
            nodes[r["from"]] >> diag.edge(r["type"].lower().replace("_", " ")) >> nodes[r["to"]]
        legend = "   ".join(f"{g['id'].split('-')[1]} = {g['name']}" for g in m["groups"])
        diag.text(legend, size=11, font="serif").at(40, 10)
        diag.caption(f"**Figure 4:** Component relationship graph ({len(m['components'])} components, "
                     f"{len(m['relationships'])} typed relationships)", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
