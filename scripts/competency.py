#!/usr/bin/env python3
"""Run the SPARQL competency questions in ontology/competency/ against all tiers,
instances and the worked assurance-case example; compare with expected.json.

Requires: rdflib, pyshacl.  Run:  uv run --with rdflib --with pyshacl python scripts/competency.py
"""
import glob
import json
import os
import sys

from rdflib import Graph
from pyshacl import validate

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONT = os.path.join(ROOT, "ontology")
TIERS = ["tier1_upper_bfo", "tier2_mid", "tier3_domain_software_factory", "tier4_graph_binding"]


def load_graph():
    g = Graph()
    for n in TIERS + ["instances", os.path.join("competency", "example_assurance_case")]:
        g.parse(os.path.join(ONT, n + ".ttl"), format="turtle")
    return g


def rows(g, path):
    with open(path) as f:
        res = g.query(f.read())
    out = []
    for r in res:
        out.append({str(v): (r[v].toPython().isoformat() if hasattr(r[v].toPython(), "isoformat") else str(r[v]))
                    for v in res.vars if r[v] is not None})
    return sorted(out, key=lambda d: json.dumps(d, sort_keys=True))


def main():
    g = load_graph()
    expected = json.load(open(os.path.join(ONT, "competency", "expected.json")))
    ok = True
    # the example must itself conform to the shapes
    onto = Graph()
    for n in TIERS:
        onto.parse(os.path.join(ONT, n + ".ttl"), format="turtle")
    conforms, _, rep = validate(g, shacl_graph=os.path.join(ONT, "shapes.ttl"), ont_graph=onto, inference="rdfs")
    print("SHACL (instances + example) conforms:", conforms)
    if not conforms:
        print(rep)
        ok = False
    files = sorted(glob.glob(os.path.join(ONT, "competency", "cq*.rq")))
    names = {os.path.basename(f)[:-3] for f in files}
    if names != set(expected):
        print("MISMATCH: query files and expected.json keys differ:", sorted(names ^ set(expected)))
        ok = False
    for f in files:
        name = os.path.basename(f)[:-3]
        got = rows(g, f)
        want = sorted(expected.get(name, []), key=lambda d: json.dumps(d, sort_keys=True))
        status = "PASS" if got == want else "FAIL"
        print(f"{status} {name}: {len(got)} row(s)")
        if got != want:
            ok = False
            print("  expected:", json.dumps(want))
            print("  got:     ", json.dumps(got))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
