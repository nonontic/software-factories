# Software Factories

A position paper on software factories, with the model, ontology, graph, diagrams and sample code that support it.

**Site:** <https://nonontic.github.io/software-factories/> (paper reader, fourteen figures, component explorer, two-number assessment, quickstart).

**Thesis.** A software factory is a pipeline that turns intent into shipped software with machine gates between every stage, and its maturity is measured by where humans sit in that loop: authoring (L1), reviewing (L2), approving (L3), handling exceptions (L4), or nowhere (L5). Component strength is not enough: a level counts only when running evidence demonstrates it, and a single hard human gate caps the whole factory at that level. Everything here derives from one canonical model (`model/components.json`), so the paper, diagrams, ontology and graph cannot drift apart.

**Headline result.** Two numbers, never merged. The surveyed estate (anonymized, about 130 repositories) has an **operational autonomy level of 2** (the minimum over mandatory stages; limiting stages are intent and specification, generation, and release and deployment). Its **component maturity profile** has a mean of 2.93, which is a maturity statistic, not an autonomy level. Three blind raters scored it against `model/RUBRIC.md`; agreement is low (Krippendorff alpha 0.09 on stages, 0.25 on groups) and the five disputed stages were adjudicated by the estate owner, who accepted the medians. That adjudicator built the estate, so the decision is recorded as not independent (`model/adjudication.json`). See `model/assessment.json`.

## What changed in round 2

An external review led to a revision (lessons in [`docs/GUIDANCE.md`](docs/GUIDANCE.md)):

- **Two numbers**: operational autonomy level reported apart from the maturity profile, with rater min-max ranges and evidence confidence (Figure 12).
- **Rubric and three blind raters** with honest agreement statistics: [`model/RUBRIC.md`](model/RUBRIC.md).
- **BFO competency questions and an assurance case** (Figure 13): [`ontology/competency/README.md`](ontology/competency/README.md).
- **Risk vector with hard prohibitions**, and **false-pass rates by category with confidence intervals**.
- **Control-plane kill switch** and a **threat model** for the factory itself.
- **Research on reaching Level 4+** and the staged path L3 to L5 (Figure 14): [`research/LEVEL4-PLUS.md`](research/LEVEL4-PLUS.md), [`research/REFERENCES.md`](research/REFERENCES.md).
- **Build specification**: [`spec/README.md`](spec/README.md) and its chapters.
- **Component nature** (service, module, artifact, policy, role) in the model: a minimum viable factory is a handful of services.

![Reference architecture](diagrams/out/02_reference_architecture.svg)

![Levels ladder](diagrams/out/01_levels_ladder.svg)

## Repository map

| Path | What it holds |
|---|---|
| `paper/` | The position paper (`software-factories.md`). |
| `model/` | Source of truth: `components.json` (5 levels, 9 groups, 39 components with a `nature`, 52 typed relationships), `assessment.json` (schema v2: operational level plus maturity profile), `RUBRIC.md` and blind `raters/`. See `model/README.md`. |
| `scripts/` | Model checker, three generators, ontology validator, the quoted-count checker `check_facts.py`, and `verify.sh` (runs everything; CI runs it on every push and pull request). |
| `ontology/` | Four-tier ontology (BFO, mid-level, domain, graph binding) plus SHACL shapes and instances, in Turtle. See `ontology/README.md`. |
| `graph/` | Neo4j schema, generated load script, GraphML export and ten example queries. See `graph/README.md`. |
| `diagrams/` | Figure sources (`src/`) and rendered SVG/PNG/PDF (`out/`), built with diagrams-as-code. |
| `sample/` | `minifactory`: a stdlib-only Python spec-to-ship loop with autonomy levels L1-L5 and a test suite. |
| `spec/` | Build specification: requirements chapters, schemas, traceability. See `spec/README.md`. |
| `research/` | `LEVEL4-PLUS.md` (mechanisms, metrics, staged experiments above Level 4) and `REFERENCES.md`. |
| `docs/` | `PURPOSE.md`, `ARCHITECTURE.md`, `HOWTO.md`, `LEVELS.md`, `GUIDANCE.md`. |

## Quick start

Run every check (model integrity, generated files in sync, ontology + SHACL, sample tests, diagram render if the library is installed):

    scripts/verify.sh                 # or: scripts/verify.sh --only model|graph|ontology|sample|diagrams

Needs Python 3.11+; the ontology and sample steps use [uv](https://docs.astral.sh/uv/) to fetch `rdflib`, `pyshacl` and `pytest` on demand.

Run the sample factory (no API key, no network; a deterministic mock model is the default):

    cd sample
    PYTHONPATH=src python3 -m minifactory levels
    PYTHONPATH=src python3 -m minifactory run examples/fizzbuzz.json --level L4 --out build/ --buggy-attempts 1

Expected: `SHIPPED level=L4 attempts=2 escalations=0 -> build/fizzbuzz-0.1.0`. The first mock attempt is deliberately buggy, so you see a gate fail and the repair loop fix it. Alternatively `pip install -e sample` and drop `PYTHONPATH=src`. At L1-L3 a human is prompted; add `--approve` to auto-approve. See `sample/README.md` and `docs/HOWTO.md`.

## Graph (Neo4j 5)

    cat graph/schema.cypher graph/model.cypher | cypher-shell -u neo4j -p <password>

Result: 53 nodes (5 levels, 9 groups, 39 components) and 95 relationships. Details and the ten queries: `graph/README.md`.

## Validate the ontology

    uv run --with rdflib --with pyshacl python scripts/validate_ontology.py

Expected: 1,889 triples across the seven files (six tiers plus the competency example), 67 tier-3 classes all reaching BFO, `SHACL conforms: True`.

## Re-render the diagrams

Figures use [diagrams-as-code](https://github.com/bsommers/diagrams-as-code) with the `paper` theme (white background, black text).

    pip install "git+https://github.com/bsommers/diagrams-as-code@v0.23.0"
    python3 diagrams/src/01_levels_ladder.py          # writes diagrams/out/01_levels_ladder.{svg,png,pdf}

Each script in `diagrams/src/` renders one figure and reads `model/components.json`; pass an output directory as the first argument to write elsewhere.

## Privacy

The assessed estate is anonymized. No names of its repositories, projects, hosts or people appear anywhere in this repository; findings use the generic component names from the model. The only names present are public ones: the license holder and the public diagrams-as-code library this repository depends on.

## License

Apache-2.0. See `LICENSE`. Contributions: `CONTRIBUTING.md`.
