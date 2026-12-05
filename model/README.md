# model/

The canonical, repository-agnostic model. Everything else is derived from it.

| File | Content |
|---|---|
| `components.json` | `levels` (5), `groups` (9), `components` (39), `relationships` (52, 21 types). Source of truth. |
| `assessment.json` | Level assessment of an anonymized estate: overall 2.9, per-group scores, evidence, gaps, targets, cross-cutting findings, blockers to the next level. |

## Rules

- Component IDs (`C-*`), group IDs (`G-*`) and level IDs (`L1`-`L5`) are permanent. Add new IDs; never rename.
- Relationship tuples `(from, type, to)` are unique and both endpoints must exist.
- Descriptions are generic. Never put a surveyed project, host or person name in either file.

## Groups

G-INT Intent & Specification, G-PLN Planning & Orchestration, G-GEN Generation, G-VER Verification & Assurance, G-SAF Isolation & Safety, G-REL Integration & Release, G-KNW Knowledge & Memory, G-GOV Governance & Evolution, G-SUB Execution Substrate.

## Check

    python3 scripts/check_model.py

Prints `model: 9 groups, 39 components, 52 relationships, 0 errors`. It checks level ids, unique component ids, group references, non-empty descriptions, no empty groups, relationship endpoints, and that `assessment.json` groups exist with levels in 1.0-5.0.

## Regenerate derived files

    python3 scripts/gen_ontology.py && python3 scripts/gen_instances.py && python3 scripts/gen_cypher.py

See `docs/HOWTO.md` for the add-a-component and re-assess recipes and the `assessment.json` schema.
