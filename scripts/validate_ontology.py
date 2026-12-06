#!/usr/bin/env python3
"""Parse all TTL tiers, check BFO reachability of tier-3 classes, run SHACL, print counts.

Requires: rdflib, pyshacl.  Run:  uv run --with rdflib --with pyshacl python scripts/validate_ontology.py
"""
import os
import sys

from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
from pyshacl import validate

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["tier1_upper_bfo", "tier2_mid", "tier3_domain_software_factory", "tier4_graph_binding", "shapes", "instances"]
SF = Namespace("https://w3id.org/software-factory/sf#")
BFO = "http://purl.obolibrary.org/obo/BFO_"


def load(name):
    g = Graph()
    g.parse(os.path.join(ROOT, "ontology", name + ".ttl"), format="turtle")
    return g


def main():
    graphs = {n: load(n) for n in FILES}
    graphs["competency/example_assurance_case"] = load("competency/example_assurance_case")
    for n, g in graphs.items():
        print(f"{n}.ttl: {len(g)} triples")
    print("total triples:", sum(len(g) for g in graphs.values()))

    onto = Graph()
    for n in FILES[:4]:
        onto += graphs[n]
    ok = True

    # every class/property in tiers 1-4 has label and definition
    for n in FILES[:4]:
        g = graphs[n]
        for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty):
            for s in g.subjects(RDF.type, t):
                if isinstance(s, URIRef):
                    from rdflib.namespace import SKOS
                    if not (s, RDFS.label, None) in g or not (s, SKOS.definition, None) in g:
                        print("MISSING label/definition:", s)
                        ok = False

    # tier-3 classes reach a BFO class
    t3 = graphs["tier3_domain_software_factory"]
    classes = [s for s in t3.subjects(RDF.type, OWL.Class) if str(s).startswith(str(SF))]
    bad = []
    for c in classes:
        if not any(str(a).startswith(BFO) for a in onto.transitive_objects(c, RDFS.subClassOf)):
            bad.append(c)
    print(f"tier-3 classes: {len(classes)}; reaching BFO: {len(classes) - len(bad)}")
    for b in bad:
        print("NO BFO ANCESTOR:", b)
        ok = False

    # SHACL
    data = graphs["instances"] + graphs["competency/example_assurance_case"]
    conforms, _, report = validate(data, shacl_graph=graphs["shapes"], ont_graph=onto,
                                   inference="rdfs", abort_on_first=False)
    print("SHACL conforms:", conforms)
    if not conforms:
        print(report)
        ok = False

    data = graphs["instances"]
    comps = set(data.subjects(RDF.type, SF.FactoryComponent)) | {
        s for s, _, o in data.triples((None, SF.memberOfGroup, None))}
    rels = sum(1 for s, p, o in data if str(p).startswith(str(SF)) and p not in (SF.memberOfGroup, SF.nextLevel, SF.humanRole, SF.levelNumber))
    print(f"component individuals: {len(comps)}; relationship triples: {rels}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
