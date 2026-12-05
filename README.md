# Software Factories

A position paper on software factories, with the model, ontology, graph, diagrams and sample code that support it.

**Site:** <https://nonontic.github.io/software-factories/> (paper reader, figure gallery, component explorer, quickstart).

**Thesis.** A software factory is a pipeline that turns intent into shipped software with machine gates between every stage, and its maturity is measured by where humans sit in that loop: authoring (L1), reviewing (L2), approving (L3), handling exceptions (L4), or nowhere (L5). Component strength is not enough: a level counts only when running evidence demonstrates it, and a single hard human gate caps the whole factory at that level. Everything here derives from one canonical model (`model/components.json`), so the paper, diagrams, ontology and graph cannot drift apart.

**Headline result.** A surveyed engineering estate (anonymized, about 130 repositories) assesses at **2.9: late Level 2 / early Level 3**. Level 3 mechanisms exist and pass their tests, Level 3 operation is partial, and Level 4 is not demonstrated. See `model/assessment.json`.

![Reference architecture](diagrams/out/02_reference_architecture.svg)

![Levels ladder](diagrams/out/01_levels_ladder.svg)

## Repository map

| Path | What it holds |
|---|---|
| `paper/` | The position paper (`software-factories.md`). |
| `model/` | Source of truth: `components.json` (5 levels, 9 groups, 39 components, 52 typed relationships) and `assessment.json` (per-group scores). See `model/README.md`. |
| `scripts/` | Model checker, three generators, ontology validator, and `verify.sh` (runs everything). |
| `ontology/` | Four-tier ontology (BFO, mid-level, domain, graph binding) plus SHACL shapes and instances, in Turtle. See `ontology/README.md`. |
| `graph/` | Neo4j schema, generated load script, GraphML export and ten example queries. See `graph/README.md`. |
| `diagrams/` | Figure sources (`src/`) and rendered SVG/PNG/PDF (`out/`), built with diagrams-as-code. |
| `sample/` | `minifactory`: a stdlib-only Python spec-to-ship loop with autonomy levels L1-L5 and a test suite. |
| `docs/` | `PURPOSE.md`, `ARCHITECTURE.md`, `HOWTO.md`, `LEVELS.md`. |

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

Expected: 1,659 triples across the six files, 62 tier-3 classes all reaching BFO, `SHACL conforms: True`.

## Re-render the diagrams

Figures use [diagrams-as-code](https://github.com/bsommers/diagrams-as-code) with the `paper` theme (white background, black text).

    pip install git+https://github.com/bsommers/diagrams-as-code
    python3 diagrams/src/01_levels_ladder.py          # writes diagrams/out/01_levels_ladder.{svg,png,pdf}

Each script in `diagrams/src/` renders one figure and reads `model/components.json`; pass an output directory as the first argument to write elsewhere.

## Privacy

The assessed estate is anonymized. No repository, project, host or person names appear anywhere in this repository; findings use the generic component names from the model.

## License

Apache-2.0. See `LICENSE`. Contributions: `CONTRIBUTING.md`.
