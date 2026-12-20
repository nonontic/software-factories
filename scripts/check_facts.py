#!/usr/bin/env python3
"""Compute the repository's headline counts and check every number the docs quote.

Writes model/facts.json (GENERATED, deterministic) and scans the published Markdown and
HTML for phrases such as "39 components" or "1,889 triples". A quoted count that does not
match the computed fact fails the check, so the docs cannot drift from the model again.

Requires rdflib (ontology counts) and pytest (sample test count):
    uv run --with rdflib --with pytest python scripts/check_facts.py [--check]
--check: fail if model/facts.json is stale instead of rewriting it.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from rdflib import OWL, RDF, Graph

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import specreq  # noqa: E402

FACTS = ROOT / "model" / "facts.json"
SF = "https://w3id.org/software-factory/sf#"
TTL = ["tier1_upper_bfo", "tier2_mid", "tier3_domain_software_factory", "tier4_graph_binding",
       "shapes", "instances", "competency/example_assurance_case"]

# Files whose quoted counts are checked.
DOCS = ["README.md", "CONTRIBUTING.md", "paper/software-factories.md", "docs/index.html",
        *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md")),
        "model/README.md", "ontology/README.md", "graph/README.md", "diagrams/README.md",
        "sample/README.md", "spec/README.md", "spec/01-architecture.md", "spec/13-traceability.md"]

# noun phrase -> fact keys whose values are valid for it ("relationships" is 52 typed or 95 in the graph)
NOUNS = {
    "tier-3 classes": ["tier3_classes"],
    "triples": ["ontology_triples"],
    "typed relationships": ["model_relationships"],
    "relationships": ["model_relationships", "graph_relationships"],
    "nodes": ["graph_nodes"],
    "components": ["components"],
    "groups": ["groups"],
    "levels": ["levels"],
    "figures": ["figures"],
    "queries": ["queries"],
    "tests": ["sample_tests"],
    "requirements": ["requirements"],
}
WORDS = {"five": 5, "nine": 9, "ten": 10, "fourteen": 14}
NUM = r"(\d{1,3}(?:,\d{3})+|\d+|" + "|".join(WORDS) + r")"
PATTERN = re.compile(NUM + r" (" + "|".join(sorted(map(re.escape, NOUNS), key=len, reverse=True)) + r")\b",
                     re.IGNORECASE)

# Quoted counts that describe something else (another estate, a subset, a per-level split).
# Each entry is (file, text that must appear on the line); keep it short and specific.
IGNORE = [
    ("paper/software-factories.md", "1,830 tests"),   # the surveyed estate's own suite
    ("research/LEVEL4-PLUS.md", "571 tests"),
    ("spec/README.md", "5 requirements"),
    ("docs/HOWTO.md", "3 classes"),
    ("ontology/README.md", "3 classes"),
]


def compute() -> dict:
    m = json.loads((ROOT / "model" / "components.json").read_text(encoding="utf-8"))
    graphs = {}
    for n in TTL:
        g = Graph()
        g.parse(ROOT / "ontology" / f"{n}.ttl", format="turtle")
        graphs[n] = g
    t3 = graphs["tier3_domain_software_factory"]
    cypher = (ROOT / "graph" / "model.cypher").read_text(encoding="utf-8")
    queries = (ROOT / "graph" / "queries.cypher").read_text(encoding="utf-8")
    reqs = specreq.parse()
    return {
        "levels": len(m["levels"]),
        "groups": len(m["groups"]),
        "components": len(m["components"]),
        "model_relationships": len(m["relationships"]),
        "graph_nodes": len(re.findall(r"^MERGE \(n:", cypher, re.M)),
        "graph_relationships": len(re.findall(r"\]->", cypher)),
        "queries": len(re.findall(r"^// Q\d+\.", queries, re.M)),
        "figures": len(list((ROOT / "diagrams" / "src").glob("[0-9][0-9]_*.py"))),
        "ontology_triples": sum(len(g) for g in graphs.values()),
        "tier3_classes": sum(1 for s in t3.subjects(RDF.type, OWL.Class) if str(s).startswith(SF)),
        "sample_tests": sample_tests(),
        "requirements": len(reqs),
        "requirements_by_level": {lv: sum(1 for r in reqs if r.level == lv) for lv in specreq.LEVELS},
    }


def sample_tests() -> int:
    env = {**os.environ, "PYTHONPATH": "src"}
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT / "sample", env=env, capture_output=True, text=True, check=True).stdout
    m = re.search(r"(\d+) tests? collected", out)
    if not m:
        raise SystemExit("could not count sample tests:\n" + out[-500:])
    return int(m.group(1))


def to_int(s: str) -> int:
    return WORDS[s.lower()] if s.lower() in WORDS else int(s.replace(",", ""))


def scan(facts: dict) -> list[str]:
    errs = []
    for rel in DOCS:
        path = ROOT / rel
        if not path.exists():
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for mt in PATTERN.finditer(line):
                n, noun = to_int(mt.group(1)), mt.group(2).lower()
                if any(f == rel and t in line for f, t in IGNORE):
                    continue
                valid = {facts[k] for k in NOUNS[noun]}
                if n not in valid:
                    errs.append(f"{rel}:{i}: says '{mt.group(0)}', facts give {sorted(valid)}")
    return errs


def main() -> int:
    facts = compute()
    text = json.dumps(facts, indent=2, sort_keys=True) + "\n"
    errs = []
    if "--check" in sys.argv:
        if not FACTS.exists() or FACTS.read_text(encoding="utf-8") != text:
            errs.append("model/facts.json is stale: run scripts/check_facts.py")
    else:
        FACTS.write_text(text, encoding="utf-8")
    errs += scan(facts)
    print("   facts: " + ", ".join(f"{k}={v}" for k, v in facts.items() if not isinstance(v, dict)))
    for e in errs:
        print("   ERROR " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
