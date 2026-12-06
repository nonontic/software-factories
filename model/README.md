# model/

The canonical, repository-agnostic model. Everything else is derived from it.

| File | Content |
|---|---|
| `components.json` | `levels` (5), `groups` (9), `components` (39, each with a `nature`), `relationships` (52, 21 types). Source of truth. |
| `assessment.json` | Assessment (schema 2) of an anonymized estate, **generated** by `scripts/consolidate_assessment.py`; do not edit by hand. Two numbers: `operational_autonomy` (integer, minimum over mandatory stages, with limiting stages) and `maturity_profile` (fractional score per group, median of raters, with per-rater scores, evidence confidence, evidence, gaps), plus `maturity_mean` (a statistic, not a level), `targets`, agreement statistics, and `adjudication` items. |
| `RUBRIC.md` | Evidence grades E0-E3 and the scoring rules the raters follow. |
| `raters/R1.json` ... `R3.json` | The three anonymised blind rater files (survey notes, code inspection, run records). Inputs to consolidation. |
| `assessment_context.json` | Hand-maintained: subject, per-group targets, prior gaps, cross-cutting findings, blockers. No scores live here. |
| `assessment.example.json` | Illustrative v2-shaped data for figure 12; not a real assessment. |

## Rules

- Component IDs (`C-*`), group IDs (`G-*`) and level IDs (`L1`-`L5`) are permanent. Add new IDs; never rename.
- Relationship tuples `(from, type, to)` are unique and both endpoints must exist.
- Descriptions are generic. Never put a surveyed project, host or person name in either file.

## Architectural nature

Every component has a required `nature` (defined once in the top-level `natures` object) plus an optional `nature_note` where the choice is not obvious. Counts: 8 service, 18 module, 7 artifact, 4 policy, 2 role.

| Nature | Meaning |
|---|---|
| `service` | An independently deployable runtime process or hosted system with its own lifecycle. |
| `module` | Code that lives inside a service or library; not deployed on its own. |
| `artifact` | A record or data object with an integrity mechanism, such as a lock manifest or ledger entries. |
| `policy` | A declarative rule or governance mechanism enforced by other components. |
| `role` | A logical responsibility that a human or an agent fills. |

A minimum viable factory needs only a handful of services: the Swarm Orchestrator (C-ORCH, or a single script in its place), the Agent Runtime (C-AGENT), an Execution Sandbox (C-SANDBOX), CI Runners (C-CI) and a model host (C-MODELHOST, usually a hosted API). Everything else in the reference architecture is a module inside those services, a data artifact, a policy or a role; the Knowledge Graph (C-KG) and the build and VM substrates (C-BUILDNODE, C-VMRUN) are optional additions. The `minifactory` reference implementation is a single process that contains every module it implements.

## Groups

G-INT Intent & Specification, G-PLN Planning & Orchestration, G-GEN Generation, G-VER Verification & Assurance, G-SAF Isolation & Safety, G-REL Integration & Release, G-KNW Knowledge & Memory, G-GOV Governance & Evolution, G-SUB Execution Substrate.

## Check

    python3 scripts/check_model.py

Prints `model: 9 groups, 39 components, 52 relationships, 0 errors`. It checks level ids, unique component ids, group references, non-empty descriptions, a valid `nature` on every component (it also prints counts by nature), no empty groups, relationship endpoints, and, for `assessment.json` and the example, that schema_version is 2, there is no `overall_level` key, the operational level is an integer equal to the minimum of the mandatory stage medians, and profile scores are in 1.0-5.0.

## Regenerate derived files

    python3 scripts/gen_ontology.py && python3 scripts/gen_instances.py && python3 scripts/gen_cypher.py

See `docs/HOWTO.md` for the add-a-component and re-assess recipes and the `assessment.json` schema.

## Assessment

    python3 scripts/consolidate_assessment.py          # regenerate assessment.json
    python3 scripts/consolidate_assessment.py --check  # exit 1 on drift (used by verify.sh)

Consolidation takes the median per stage and per group, reports per-rater values, all-agree share, spread, mean absolute pairwise difference and Krippendorff's alpha (interval metric, across groups and across stages), and lists every stage where raters disagree and every group with spread above 1.0 under `adjudication` with `status: pending`. Nothing is marked resolved until a human decides. Decisions live in `model/adjudication.json` (item, decision, who decided, date, and whether the adjudicator is independent of the subject); the consolidation applies them and sets `status: adjudicated`. Evidence confidence per item is the best grade (E1 low, E2 medium, E3 high) cited by a majority of raters.
