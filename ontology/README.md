# ontology/

A four-tier ontology of the software-factory model, in Turtle, aligned to Basic Formal Ontology (BFO 2020).

| Tier | File | Origin | IRI |
|---|---|---|---|
| 1. Upper | `tier1_upper_bfo.ttl` | hand-written | `http://purl.obolibrary.org/obo/bfo/software-factory-subset` (classes use official `BFO_` ids) |
| 2. Mid-level | `tier2_mid.ttl` | hand-written | `https://w3id.org/software-factory/mid#` |
| 3. Domain | `tier3_domain_software_factory.ttl` | generated | `https://w3id.org/software-factory/sf#` |
| 4. Graph binding | `tier4_graph_binding.ttl` | generated | `https://w3id.org/software-factory/graph` |
| Constraints | `shapes.ttl` | generated | `https://w3id.org/software-factory/shapes` |
| Instances | `instances.ttl` | generated | individuals in `https://w3id.org/software-factory/id/` |
| Competency | `competency/` | hand-written | worked assurance case and SPARQL competency questions, see `competency/README.md` |

## What each tier does

1. **Tier 1** is a subset of BFO (Entity, Continuant, Occurrent, and the classes the upper tiers need). Labels and definitions paraphrase BFO 2020; the authoritative axioms live in the published release.
2. **Tier 2** adds IAO and Common-Core-style classes: information content entities, directives, artifacts, agents, organizations, acts, capabilities.
3. **Tier 3** has `sf:FactoryComponent`, `sf:ComponentGroup`, `sf:FactoryLevel`, one class per component (for example `sf:Planner`), and one object property per relationship type (for example `sf:feeds`).
4. **Tier 4** records how classes and properties map to property-graph labels and relationship types (`sf:graphLabel`, `sf:graphRelType`), tying the ontology to `graph/`.

Each tier imports the one below it. Instances (`inst:C-PLANNER` and so on) are separate from the schema; `shapes.ttl` constrains them (one group per component, label and description present, relationship domain and range).

## Validate

    uv run --with rdflib --with pyshacl python scripts/validate_ontology.py

Expected output ends with:

    total triples: 1889
    tier-3 classes: 67; reaching BFO: 67
    SHACL conforms: True
    component individuals: 39; relationship triples: 52

Per-file triples: tier 1: 128, tier 2: 121, tier 3: 641, tier 4: 73, shapes: 446, instances: 399 (changes as instances are populated), example assurance case: 81. The validator also fails if any class or property in tiers 1-4 lacks `rdfs:label` or `skos:definition`.

## Competency questions

    uv run --quiet --with rdflib --with pyshacl python scripts/competency.py

Runs the SPARQL questions in `competency/` (components versus executions, directive versus descriptive, claim traceability) against all tiers, the instances and a worked assurance case, and compares with `competency/expected.json`. `sf:architecturalNature` (service, module, artifact, policy, role) is an optional string on components, constrained by SHACL.

## Regenerate

Tiers 3-4, shapes and instances come from `model/components.json` via `scripts/gen_ontology.py` and `scripts/gen_instances.py`. Do not edit them by hand; edit the generator or the model. Extend tiers 1-2 by hand (see `docs/HOWTO.md`).
