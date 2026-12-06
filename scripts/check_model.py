#!/usr/bin/env python3
"""Check model/components.json for referential integrity (stdlib only)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
m = json.loads((ROOT / "model/components.json").read_text())
errs = []
levels = [l["id"] for l in m["levels"]]
if levels != ["L1", "L2", "L3", "L4", "L5"]:
    errs.append(f"levels must be L1..L5, got {levels}")
groups = {g["id"] for g in m["groups"]}
natures = set(m.get("natures", {}))
if natures != {"service", "module", "artifact", "policy", "role"}:
    errs.append(f"top-level natures must define exactly service, module, artifact, policy, role; got {sorted(natures)}")
ids = [c["id"] for c in m["components"]]
if len(ids) != len(set(ids)):
    errs.append("duplicate component ids")
for c in m["components"]:
    if c["group"] not in groups:
        errs.append(f"{c['id']}: unknown group {c['group']}")
    if c.get("nature") not in natures:
        errs.append(f"{c['id']}: nature {c.get('nature')!r} not in {sorted(natures)}")
    if not c.get("description"):
        errs.append(f"{c['id']}: missing description")
for g in groups:
    if not any(c["group"] == g for c in m["components"]):
        errs.append(f"group {g} has no components")
known = set(ids)
seen = set()
for r in m["relationships"]:
    key = (r["from"], r["type"], r["to"])
    if key in seen:
        errs.append(f"duplicate relationship {key}")
    seen.add(key)
    for end in ("from", "to"):
        if r[end] not in known:
            errs.append(f"relationship endpoint {r[end]} unknown")
MANDATORY = ["intent-spec", "planning", "generation", "verification", "merge", "release-deploy"]
for name in ("assessment.json", "assessment.example.json"):
    a = ROOT / "model" / name
    if not a.exists():
        continue
    s = json.loads(a.read_text())
    tag = f"{name}"
    if s.get("schema_version") != 2:
        errs.append(f"{tag}: schema_version must be 2")
    if "overall_level" in s:
        errs.append(f"{tag}: 'overall_level' is forbidden; report operational_autonomy and maturity_mean")
    op = s.get("operational_autonomy", {})
    lvl = op.get("level")
    if not isinstance(lvl, int) or isinstance(lvl, bool) or not 1 <= lvl <= 5:
        errs.append(f"{tag}: operational_autonomy.level must be an int in 1..5")
    med = {x["stage"]: x["level"] for x in s.get("stages", [])}
    if [m for m in MANDATORY if m not in med]:
        errs.append(f"{tag}: missing mandatory stages")
    else:
        want = min(med[m] for m in MANDATORY)
        if lvl != want:
            errs.append(f"{tag}: operational level {lvl} != min of mandatory stage levels {want}")
        if sorted(op.get("limiting_stages", [])) != sorted(m for m in MANDATORY if med[m] == want):
            errs.append(f"{tag}: limiting_stages do not match the stages at the minimum")
    for pg in s.get("maturity_profile", []):
        if pg["group"] not in groups:
            errs.append(f"{tag}: unknown group {pg['group']}")
        if not 1.0 <= pg["score"] <= 5.0:
            errs.append(f"{tag}: {pg['group']} score out of range")
    if {p["group"] for p in s.get("maturity_profile", [])} != groups:
        errs.append(f"{tag}: maturity_profile must cover every group")
for e in errs:
    print("ERROR", e)
print(f"model: {len(groups)} groups, {len(ids)} components, {len(m['relationships'])} relationships, {len(errs)} errors")
counts = {n: sum(1 for c in m["components"] if c.get("nature") == n) for n in m.get("natures", {})}
print("nature: " + ", ".join(f"{n} {k}" for n, k in counts.items()))
sys.exit(1 if errs else 0)
