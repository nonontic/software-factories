# Architecture

How the parts of this repository relate. One file is the source of truth; everything else is derived from it or cites it.

## Overview

    model/components.json  (levels, groups, components, relationships)  SOURCE OF TRUTH
        |            |                      |                    |
        |            |                      |                    +--> diagrams/src/*.py --> diagrams/out/*.{svg,png,pdf}
        |            |                      +--> paper/software-factories.md (cites component IDs, figures)
        |            +--> scripts/gen_cypher.py   --> graph/{schema,model}.cypher, model.graphml
        +--> scripts/gen_instances.py --> ontology/instances.ttl
        +--> scripts/gen_ontology.py  --> ontology/{tier3,tier4,shapes}.ttl

    model/assessment.json   scores each group against the levels (checked by scripts/check_model.py)
    ontology/tier1_upper_bfo.ttl, tier2_mid.ttl   hand-written upper tiers
    sample/ (minifactory)   module docstrings reference component IDs (C-*)
    scripts/verify.sh       runs every check

Generators are deterministic: re-running them yields byte-identical files, and `--check` modes fail when a generated file is stale. Generated files carry a `GENERATED ... Do not edit` header. Edit the model, then regenerate.

## Generation data flow

```mermaid
flowchart LR
  M[model/components.json] --> CM[check_model.py]
  M --> GI[gen_instances.py]
  M --> GO[gen_ontology.py]
  M --> GC[gen_cypher.py]
  M --> D[diagrams/src/*.py]
  A[model/assessment.json] --> CM
  A --> D
  GI --> I[ontology/instances.ttl]
  GO --> T3[tier3 domain.ttl]
  GO --> T4[tier4 graph binding.ttl]
  GO --> SH[shapes.ttl]
  GC --> S[graph/schema.cypher]
  GC --> G[graph/model.cypher]
  GC --> X[graph/model.graphml]
  D --> F[diagrams/out/*.svg png pdf]
  T1[tier1 BFO.ttl] --> V[validate_ontology.py]
  T2[tier2 mid.ttl] --> V
  T3 --> V
  T4 --> V
  SH --> V
  I --> V
  G --> N[(Neo4j)]
  S --> N
  M -.cited by.-> P[paper/software-factories.md]
  F -.figures.-> P
```

## The four-tier ontology stack

```mermaid
flowchart TB
  T1["Tier 1: BFO 2020 subset (hand-written)<br/>Entity, Continuant, Occurrent, ..."]
  T2["Tier 2: Mid-level (hand-written)<br/>information, artifacts, agents, acts, capabilities"]
  T3["Tier 3: Software factory domain (generated)<br/>FactoryComponent, ComponentGroup, FactoryLevel, one class per component, relationship properties"]
  T4["Tier 4: Graph binding (generated)<br/>sf:graphLabel and sf:graphRelType annotations"]
  I["instances.ttl: 39 components, 9 groups, 5 levels, 52 relationships<br/>shapes.ttl: SHACL constraints"]
  T4 -->|owl:imports| T3 -->|owl:imports| T2 -->|owl:imports| T1
  I -->|instances of| T3
  I -.validated by.-> T3
  T4 -.maps to.-> N[(Neo4j labels and relationship types)]
```

Every tier-3 class must reach a BFO class through `rdfs:subClassOf` (62 of 62 do), and every class and property in tiers 1-4 needs a label and a `skos:definition`; `scripts/validate_ontology.py` enforces both, then runs SHACL on the instances.

## The minifactory run loop

```mermaid
flowchart TD
  S[Spec JSON] --> SG{Spec gate<br/>C-SPECGATE}
  SG -- rejected --> R1[status: spec_rejected]
  SG -- accepted --> PL[Plan task DAG<br/>C-PLANNER]
  PL --> TS[Synthesize tests<br/>C-TESTSYN]
  TS --> TL[Hash-lock tests<br/>C-TESTLOCK]
  TL --> K{Kill switch engaged?<br/>C-KILL}
  K -- yes --> H[status: halted]
  K -- no --> B{Budget exhausted or<br/>same gate failing 3x?<br/>C-BUDGET}
  B -- yes, level L4 --> E{{Escalation: ask human<br/>approved: extend budget}}
  E -- denied or too many --> R2[status: rejected]
  B -- yes, other levels --> F[status: failed]
  B -- no --> GEN[Generate candidate<br/>C-LLM, C-AGENT]
  E -- approved --> K
  GEN --> AC{{L1-L2: approve change?}}
  AC -- denied --> R3[status: rejected]
  AC -- ok --> G1[policy gate<br/>C-STATIC]
  G1 --> G2[secrets gate<br/>C-STATIC]
  G2 --> G3[test-lock gate<br/>C-TESTLOCK]
  G3 --> G4[unit gate in sandbox<br/>C-GATES, C-SANDBOX]
  G1 & G2 & G3 & G4 -- first failure: detail becomes feedback --> K
  G4 -- all pass --> MG{{L1-L3: approve merge?}}
  MG --> RL{{L1-L3: approve release?}}
  RL --> K2{Kill switch again}
  K2 -- clear --> PK[Package release<br/>C-PACKAGER]
  PK --> OK[status: shipped]
  MG & RL -- denied --> R2
  K2 -- engaged --> H
```

Every event (`run_start`, `spec_gate`, `plan`, `tests_locked`, `attempt`, `gate`, `approval`, `escalation`, `release`, `run_end`) is appended to the JSONL ledger (C-TELEMETRY).

Autonomy-level decision points (`AutonomyLevel.approval_stages`):

| Level | Human asked at |
|---|---|
| L1, L2 | each change, merge, release |
| L3 | merge, release |
| L4 | escalation only (budget exhausted, or one gate failed 3 times in a row; at most 2 escalations) |
| L5 | never; the kill switch still applies |

## minifactory modules and component IDs

| Module | Component ID(s) | Role |
|---|---|---|
| `spec.py` | C-SPECGATE | `Spec` with executable-example criteria; `SpecGate` scores ambiguity in [0,1], default threshold 0.25. |
| `planner.py` | C-PLANNER | Task DAG with deterministic topological order; rejects cycles. |
| `testsynth.py` | C-TESTSYN | Acceptance criteria to `unittest` source. |
| `testlock.py` | C-TESTLOCK | SHA-256 manifest so a generator cannot weaken the tests. |
| `generators.py` | C-LLM, C-AGENT | `DeterministicMockGenerator` (default, offline) and optional `AnthropicGenerator`. |
| `sandbox.py` | C-SANDBOX | Subprocess with temp dir, `python -I`, scrubbed env, timeout, rlimits. A teaching sandbox, not a security boundary. |
| `gates.py` | C-GATES, C-STATIC | `policy`, `secrets`, `testlock`, `unit` gates, cheapest first, stop at first failure. |
| `budget.py` | C-BUDGET | Attempts, wall-clock and token limits. |
| `killswitch.py` | C-KILL | Sentinel file halts the loop at every level. |
| `ledger.py` | C-TELEMETRY | Append-only JSONL, deterministic with an injected clock. |
| `release.py` | C-PACKAGER | Versioned output directory: solution, tests, `MANIFEST.json`, `CHANGELOG.md`. |
| `factory.py` | loop and autonomy levels | `Factory.run`, `AutonomyLevel`, `RunResult`. |
| `cli.py` | entry point | `levels` and `run` subcommands. |

Seams are injectable (generator, approver callback, clock, ledger, kill switch), so the whole loop is testable offline and deterministically.

## Architectural nature of the components

The 39 components are logical building blocks, not 39 services. Each carries a `nature` in `model/components.json`:

| Nature | Count | Meaning | Components |
|---|---|---|---|
| service | 8 | An independently deployable runtime process or hosted system with its own lifecycle. | C-ORCH, C-AGENT, C-SANDBOX, C-CI, C-KG, C-BUILDNODE, C-VMRUN, C-MODELHOST |
| module | 18 | Code that lives inside a service or library; not deployed on its own. | C-INTAKE, C-SPECGATE, C-PLANNER, C-ROUTER, C-BUDGET, C-LLM, C-CODEGEN, C-TESTSYN, C-GATES, C-STATIC, C-EVAL, C-MERGER, C-PACKAGER, C-DOCSYNC, C-DEPLOY, C-CODEIDX, C-EVOLVE, C-ASSIM |
| artifact | 7 | A record or data object with an integrity mechanism, such as a lock manifest or ledger entries. | C-CONTRACT, C-SKILLS, C-TESTLOCK, C-ONTO, C-MEMORY, C-CAPREG, C-TELEMETRY |
| policy | 4 | A declarative rule or governance mechanism enforced by other components. | C-KILL, C-SELFGUARD, C-POLICY, C-STANDARDS |
| role | 2 | A logical responsibility that a human or an agent fills. | C-REVIEW, C-WORKSTN |

Only 8 are services: Swarm Orchestrator (C-ORCH), Agent Runtime (C-AGENT), Execution Sandbox (C-SANDBOX), CI Runners (C-CI), Knowledge Graph (C-KG), Remote Build Node (C-BUILDNODE), Ephemeral VM Runners (C-VMRUN), Model Hosts (C-MODELHOST).

A minimum viable factory needs only a handful of services: the Swarm Orchestrator (C-ORCH, or a single script in its place), the Agent Runtime (C-AGENT), an Execution Sandbox (C-SANDBOX), CI Runners (C-CI) and a model host (C-MODELHOST, usually a hosted API). Everything else in the reference architecture is a module inside those services, a data artifact, a policy or a role; the Knowledge Graph (C-KG) and the build and VM substrates (C-BUILDNODE, C-VMRUN) are optional additions. The `minifactory` reference implementation is a single process that contains every module it implements.

## Model structure

`components.json` holds `levels` (L1-L5), `groups` (G-INT, G-PLN, G-GEN, G-VER, G-SAF, G-REL, G-KNW, G-GOV, G-SUB), `components` (C-*, each in one group and tagged with an architectural `nature`) and `relationships` (`from`, `type`, `to`; 21 types such as FEEDS, INVOKES, RUNS_ON, UPDATES). IDs are never renamed; additions get new IDs. Group labels in Neo4j and class names in the ontology are derived from names by `sfmodel.pascal`, and relationship property names by `sfmodel.camel_rel`.
