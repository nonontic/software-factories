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
ids = [c["id"] for c in m["components"]]
if len(ids) != len(set(ids)):
    errs.append("duplicate component ids")
for c in m["components"]:
    if c["group"] not in groups:
        errs.append(f"{c['id']}: unknown group {c['group']}")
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
a = ROOT / "model/assessment.json"
if a.exists():
    s = json.loads(a.read_text())
    for pg in s["per_group"]:
        if pg["group"] not in groups:
            errs.append(f"assessment: unknown group {pg['group']}")
        if not 1.0 <= pg["level"] <= 5.0:
            errs.append(f"assessment: {pg['group']} level out of range")
for e in errs:
    print("ERROR", e)
print(f"model: {len(groups)} groups, {len(ids)} components, {len(m['relationships'])} relationships, {len(errs)} errors")
sys.exit(1 if errs else 0)
