# Diagrams

Figures for the white paper, drawn as code. Each script in `src/` exposes
`diagram()` and writes `out/NN_name.svg`, `.png` and `.pdf`, using the `paper`
theme (black on white, hairlines). Data-driven figures read `model/components.json`.

The figures are built with the pure-Python diagrams-as-code library, installed
from <https://github.com/bsommers/diagrams-as-code> at the version CI pins (v0.23.0).
CI renders every figure to check it still builds; it does not compare bytes, because the
committed renders predate v0.23.0 and differ in layout from what it produces:

```bash
pip install "git+https://github.com/bsommers/diagrams-as-code@v0.23.0"
python diagrams/render_all.py          # render everything to diagrams/out
diagrams-as-code lint diagrams/src     # report overlaps, clipped text, crossings
```

A single figure: `python diagrams/src/03_spec_to_ship_pipeline.py [out_dir]`.

| Figure | Script | Caption |
|---|---|---|
| 1 | `01_levels_ladder.py` | The five levels L1 to L5 as a staircase: name, human role, summary. |
| 2 | `02_reference_architecture.py` | Reference architecture: nine groups holding all 39 components. |
| 3 | `03_spec_to_ship_pipeline.py` | Spec-to-ship pipeline: parallel planner and test synthesizer, sandboxed agents, layered gates with a failure feedback loop, then merge, CI, package, deploy, telemetry. |
| 4 | `04_component_graph.py` | Relationship graph of every component with typed edges. |
| 5 | `05_ontology_four_tier.py` | Four-tier ontology: BFO upper, mid-level, domain, and graph/schema binding. |
| 6 | `06_verification_gates.py` | Layered gates smoke to security, with the test lock and independent review alongside. |
| 7 | `07_safety_envelope.py` | Nested containment (policy, budget, sandbox, agent) with kill switch and self-modification guard spanning all layers. |
| 8 | `08_self_evolution_loop.py` | Telemetry drives the evolution engine; the self-modification guard and gates clear every change. |
| 9 | `09_execution_substrate.py` | Generic substrate roles (model hosts, workstation, build node, VM runners) and what runs on each. |
| 10 | `10_graph_schema.py` | Property-graph schema: node labels, key properties, relationship types. |
| 11 | `11_human_involvement.py` | Human involvement by stage and level (H, A, E, none). |
| 12 | `12_assessment_bars.py` | Two panels: integer stage autonomy with the operational-level line, and group maturity with rater range and targets, from `model/assessment.json` (example data: `model/assessment.example.json`, rendered as `12_assessment.example.*`). |
| 13 | `13_assurance_case.py` | GSN-style assurance case for a level claim: context, strategies, a sub-goal per mandatory stage, ledger-query evidence under verification, an undeveloped marker and a pending assumption. |
| 14 | `14_staged_path.py` | Staged path from Level 3 to 4 to 5 (proposed thresholds), factory-run rounds between stages, shadow mode before each human function is removed, automatic demotion on breach. |

Figure 12 fails with a clear message if `model/assessment.json` is missing.
Figures 5, 10 and 11 contain illustrative content (tier-3 class names, graph
labels, the H/A/E matrix) defined in their scripts; the others derive from the model.
