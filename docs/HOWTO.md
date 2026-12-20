# How-to recipes

All commands run from the repository root. After any model change, finish with `scripts/verify.sh`.

## Add a component

1. Edit `model/components.json`: append to `components`:
   `{"id": "C-NEWTHING", "group": "G-VER", "name": "New Thing", "description": "One sentence."}`. IDs are unique, start with `C-`, and are never renamed later. The group must already exist.
2. Add at least one relationship that touches it (see next recipe), otherwise it appears as an isolated node in graph query Q8.
3. Regenerate:

       python3 scripts/gen_ontology.py
       python3 scripts/gen_instances.py
       python3 scripts/gen_cypher.py

   The component name becomes an ontology class (`sf:NewThing`, PascalCase of the name) and a Neo4j `:Component` node.
4. Run `python3 scripts/check_model.py` and `scripts/verify.sh`. Update the figures that list components (`diagrams/src/`) and any paper text that quotes counts (39 components, 52 relationships, 67 tier-3 classes).

## Add a relationship type

1. Use an existing type when possible (`FEEDS, INVOKES, RUNS_ON, UPDATES, GOVERNED_BY, ...`). A new type is UPPER_SNAKE_CASE.
2. Add edges in `relationships`: `{"from": "C-A", "type": "NEW_TYPE", "to": "C-B"}`. Endpoints must exist; duplicates are rejected.
3. For a new type, add a definition to `REL_DEF` in `scripts/gen_ontology.py`; the generated property is the camelCase form (`newType`) and needs a label and `skos:definition` to pass validation.
4. Regenerate (three generators above) and verify.

## Re-assess an estate

Method, as used for the paper (full rules in [`model/RUBRIC.md`](../model/RUBRIC.md)):

1. Survey: map every repository or system to the canonical components in `components.json`. Record evidence in generic terms; never name the surveyed projects.
2. Have at least three raters score the subject blind to each other, preferably by different methods (survey notes, code inspection, run records). Each rater writes `model/raters/R<n>.json` in the rubric's format: an integer level per mandatory stage and a fractional score (k + f) per group, with every evidence item graded E0 to E3. E0 (claimed only) never counts.
3. Keep the hand-maintained context (subject, targets, gaps, cross-cutting findings, blockers) in `model/assessment_context.json`.
4. Generate the assessment; never hand-edit it:

       python3 scripts/consolidate_assessment.py

   It computes stage and group medians, rater agreement (Krippendorff's alpha) and the **operational autonomy level**, which is the minimum over mandatory stages. It lists stage disagreements and group spreads above 1.0 as `adjudication: pending` until a person decides.
5. Report two numbers, never one: the operational level (an integer) and the component maturity profile. The profile mean is a maturity statistic, not a level.

`scripts/check_model.py` validates `model/assessment.json` (schema version 2). It rejects an `overall_level` key, and it checks that the operational level equals the minimum of the mandatory stage medians. `scripts/verify.sh` re-runs the consolidation with `--check`, so the file cannot drift from the rater files.

## Extend the ontology

- Tiers 1 and 2 are hand-written Turtle (`ontology/tier1_upper_bfo.ttl`, `tier2_mid.ttl`). Add a class with `rdfs:label`, `skos:definition` and a `rdfs:subClassOf` chain that reaches BFO.
- Tiers 3, 4, shapes and instances are generated. Change `scripts/gen_ontology.py` (or the model), regenerate, never hand-edit the output.
- Validate:

      uv run --with rdflib --with pyshacl python scripts/validate_ontology.py

  It checks parse, labels and definitions, BFO reachability of tier-3 classes, and SHACL. Update the counts in `ontology/README.md` if they change.

## Write a Cypher query

1. Load the graph (see `graph/README.md`).
2. Use labels `Component`, `Group`, `Level`, group labels such as `:VerificationAssurance`, the relationship `MEMBER_OF`, `NEXT_LEVEL` and the typed edges.
3. Append to `graph/queries.cypher` with a numbered comment, end with `;`. It must run standalone. `queries.cypher` is hand-written, not generated.

Example:

    MATCH (c:Component)-[:RUNS_ON]->(s:Component {id: 'C-BUILDNODE'})
    RETURN c.name ORDER BY c.name;

## Add a gate to minifactory

1. In `sample/src/minifactory/gates.py` write `def my_gate(source: str) -> GateResult` returning `GateResult("mygate", passed, detail)`. The `detail` text becomes repair feedback for the next attempt.
2. Insert a lambda into the `steps` list in `run_gates`. Order matters: cheapest first, execution gates last.
3. Export it in `__all__` and add a test in `sample/tests/test_tests_gates.py` (a passing and a failing candidate).
4. Run `scripts/verify.sh --only sample`.

If the gate is a new kind of component, add it to the model too and cite its ID in the module docstring.

## Run at each autonomy level

    cd sample
    PYTHONPATH=src python3 -m minifactory levels                  # show where humans approve
    PYTHONPATH=src python3 -m minifactory run examples/slugify.json --level L1 --out build/   # prompts for change, merge, release
    PYTHONPATH=src python3 -m minifactory run examples/slugify.json --level L2 --approve --out build/
    PYTHONPATH=src python3 -m minifactory run examples/roman.json --level L3 --approve --out build/   # merge, release only
    PYTHONPATH=src python3 -m minifactory run examples/fizzbuzz.json --level L4 --out build/ --buggy-attempts 1
    PYTHONPATH=src python3 -m minifactory run examples/fizzbuzz.json --level L5 --out build/

Useful flags: `--buggy-attempts N` (mock fails the first N attempts to exercise repair), `--max-attempts N` (default 5), `--ledger PATH` (JSONL event log), `--kill-file PATH` (halts if the file exists, at every level), `--generator anthropic` (needs `ANTHROPIC_API_KEY`). Exit code is 0 only when the run ships. Without `--approve`, prompts default to deny. To see L4 escalation, use `--max-attempts 1 --buggy-attempts 1`: the budget runs out, a human is asked once, and approval extends it.

New spec: a JSON file with `title`, `description`, and `criteria` of `{"function", "inputs", "expected"}`; see `sample/examples/`. The spec gate rejects ambiguous criteria (same inputs, different outputs).

## Render a figure

    pip install "git+https://github.com/bsommers/diagrams-as-code@v0.23.0"
    python3 diagrams/src/02_reference_architecture.py              # writes into diagrams/out/
    python3 diagrams/src/02_reference_architecture.py /some/dir    # writes elsewhere

Outputs are SVG, PNG and PDF using the `paper` theme. New figure: copy a script from `diagrams/src/`, name it `NN_name.py`, read data from the model through `_common.model()`, and end with `run(diagram, OUTPUT_STEM)`.
