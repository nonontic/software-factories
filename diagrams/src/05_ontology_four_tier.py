"""Figure 5: the four-tier ontology stack."""
from __future__ import annotations

from diagrams_as_code import Diagram, Style

from _common import model, run

OUTPUT_STEM = "05_ontology_four_tier"
BW, BH = 150.0, 48.0
PITCH = 190.0
X0 = 200.0
TIER_GAP = 130.0
TOP = 70.0
OPEN = {"width": 1.2, "head": "open", "routing": "direct"}
BIND = {"width": 1.2, "style": "dashed", "head": "stealth", "routing": "direct"}


def diagram() -> Diagram:
    m = model()
    n_comp = len(m["components"])
    n_rel = len({r["type"] for r in m["relationships"]})
    n_grp = len(m["groups"])
    lv = f"{m['levels'][0]['id']}..{m['levels'][-1]['id']}"
    tiers = [
        ("Tier 1:\nBFO upper", "#E9E9E9", {
            "ent": (0, "Entity"), "con": (1, "Continuant"), "ind": (2, "Independent\nContinuant"),
            "dep": (3.5, "Dependent\nContinuant"), "occ": (5, "Occurrent"), "proc": (6, "Process")}),
        ("Tier 2:\nmid-level", "#F4F4F4", {
            "agent": (2, "Agent"), "cap": (3, "Capability"), "ice": (4, "Information Content\nEntity (ICE)"),
            "dice": (5, "Directive ICE"), "pp": (6, "Planned Process")}),
        ("Tier 3:\ndomain", "#FFFFFF", {
            "grp": (1, "Component Group\n(%d groups)" % len(m["groups"])),
            "comp": (2, "Factory Component\n(%d classes)" % n_comp),
            "lvl": (3, f"Autonomy Level\n({lv})"), "role": (4, "Human Role"),
            "spec": (5, "Specification"), "task": (6, "Task / Pipeline\nStage")}),
        ("Tier 4:\ngraph and\nschema binding", "#FFFFFF", {
            "grp": (1, ":Group label"), "comp": (2, ":Component + %d group labels" % n_grp),
            "lvl": (3, ":Level label"), "role": (4, "Relationship types (%d)" % n_rel),
            "spec": (5, "SHACL shapes"), "task": (6, "Cypher constraints")}),
    ]
    with Diagram("Ontology four tiers", theme="paper") as diag:
        box: list[dict[str, object]] = []
        for ti, (title, fill, items) in enumerate(tiers):
            y = TOP + ti * (BH + TIER_GAP)
            row = {}
            diag.text("\n".join(f"**{t}**" for t in title.split("\n")), size=13, align="left").at(20, y + BH / 2, anchor="left_center")
            for key, (col, label) in items.items():
                row[key] = diag.shape(label, BW, BH, style=Style(fill=fill, font_size=12)).at(
                    X0 + col * PITCH, y)
            if ti:
                diag.polyline([(20, y - TIER_GAP / 2 - 4), (X0 + 7 * PITCH, y - TIER_GAP / 2 - 4)],
                              style=Style(stroke_width=0.5, dash="2,4"))
            box.append(row)

        def up(lo, hi, spec):
            lo.anchor("top", 0.5) >> diag.edge(**spec) >> hi.anchor("bottom", 0.5)

        t1, t2, t3, t4 = box
        for lo, hi in [("agent", "ind"), ("cap", "dep"), ("ice", "dep"), ("pp", "proc")]:
            up(t2[lo], t1[hi], OPEN)
        # Only domain classes with a tier-2 parent are linked: Specification and Factory Process
        # subclass tier-2 classes; Group, Component and Level subclass BFO directly.
        for lo, hi in [("spec", "dice"), ("task", "pp")]:
            up(t3[lo], t2[hi], OPEN)
        t2["dice"].anchor("left", 0.5) >> diag.edge(**OPEN) >> t2["ice"].anchor("right", 0.5)
        for k in t4:
            t3[k].anchor("bottom", 0.5) >> diag.edge(**BIND) >> t4[k].anchor("top", 0.5)
        ly = TOP + 4 * (BH + TIER_GAP) - TIER_GAP + 20
        diag.text("solid open arrow: *subclass of* (to the tier above);  "
                  "dashed arrow: *binds to* (domain class to its graph encoding)",
                  size=12, font="serif").at(X0, ly)
        diag.text("Group, Component and Level subclass BFO classes directly (no tier-2 parent); "
                  "Autonomy Role subclasses mid:Role.",
                  size=12, font="serif").at(X0, ly + 22)
        diag.caption("**Figure 5:** Four-tier ontology: BFO upper, mid-level, domain classes, and the "
                     "property-graph binding", small_caps=True)
    return diag


if __name__ == "__main__":
    run(diagram, OUTPUT_STEM)
