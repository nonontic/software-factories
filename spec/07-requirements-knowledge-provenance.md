# 07. Requirements: knowledge, versioning and provenance

This chapter specifies what the factory knows about itself and its work, how every artifact is versioned together, and the ledger from which every level claim is computed. It covers the **Knowledge & Memory** group, the contract registry, the capability registry and the ledger:

| Component | Nature | Role in this chapter |
|---|---|---|
| C-CONTRACT Contract & Schema Registry | artifact | Versioned contracts; change propagation |
| C-ONTO Ontology Stack | artifact | Four-tier vocabulary; SPI queries are defined over it |
| C-KG Knowledge Graph | service | Property graph of components, artifacts, requirements, executions |
| C-CODEIDX Code Graph Index | module | Symbol and call graph; impact queries |
| C-MEMORY Session Memory & Handoff | artifact | Durable context, never a verdict |
| C-CAPREG Capability Registry | artifact | Claims with proof commands |
| C-TELEMETRY Telemetry & Ledger | artifact | Append-only, tamper-evident evidence store |

It implements [GUIDANCE](../docs/GUIDANCE.md) §2.12 (version everything, together), the evidence-store half of §2.5 (competency questions as tests), and LEVEL4-PLUS §11 (the ledger as the source of evidence). Every SPI in chapter 10 ends at the ledger; if the ledger can be forged, edited or left incomplete, no level claim above L3 is worth anything.

## 1. The configuration tuple

A **configuration tuple** is the set of versions that together determine what the factory did and against what it was judged. It is the unit of reproducibility and the unit at which level claims perish (SF-ASR-001).

| Element | Identifier | Source of truth |
|---|---|---|
| Specification | `spec_id@version` | Specification store (chapter 02) |
| Contracts | `contract_id@version` for each consumed and produced contract | C-CONTRACT |
| Tests and lock | `lock_digest` (manifest digest) | C-TESTLOCK |
| Policy | `policy_version` (bundle digest) | C-POLICY |
| Constitution | `constitution_digest` | C-SELFGUARD |
| Code | `commit` | Repository |
| Ontology | `ontology_version` (digest over tiers 1 to 4 and shapes) | C-ONTO |
| Models | `model_ids[]` (provider, returned version, weights digest if local) | C-LLM |
| Factory components | `factory_release` and component digests (adapters, skills, tools) | Artifact registry |
| Plan | `plan_id` | C-PLANNER |
| Artifacts | artifact digests | Artifact registry |

The `refs` object of `ledger-event.schema.json` carries the subset relevant to each event (`spec_version`, `contract_versions`, `lock_digest`, `policy_version`, `constitution_digest`, `model_ids`, `plan_id`, `commit`).

#### SF-KNW-001 Version everything together

*Components:* C-CONTRACT, C-TESTLOCK, C-POLICY, C-ONTO · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Specifications, contracts, tests (via the lock manifest), policies, code, the ontology and released artifacts MUST each be immutable once referenced and addressed by version or content digest. A ledger event that records a decision (gate result, review verdict, merge decision, release, deploy, promotion) MUST carry the configuration tuple elements it depends on in `refs`. Mutable references (branch names, "latest", unversioned URLs) MUST NOT appear in `refs`.

#### SF-KNW-002 Deployment traces to the exact contract

*Components:* C-CONTRACT, C-DEPLOY, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Given any deployed artifact digest, a single query MUST return: the release, the merge decisions of every change in it, and for each change the specification version, the contract versions it was accepted against, the lock digest, the gate results and the model identities. The query MUST be part of the CI suite, run against the latest release, and fail if any hop is missing.

#### SF-KNW-003 Configuration change re-opens claims

*Components:* C-TELEMETRY, C-SELFGUARD · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

When any element of a domain's configuration tuple that a level claim depends on changes (a model's returned version, the policy bundle, the gate set, the constitution, the factory release), the factory MUST record a `config_change` ledger event and mark the domain's assurance case as needing re-evaluation (SF-ASR-001). Which changes are "material" MUST be declared in the constitution in advance; undeclared changes MUST be treated as material.

## 2. Contracts and change propagation

#### SF-KNW-010 Contract registry semantics

*Components:* C-CONTRACT · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test

Each contract (API schema, event schema, file format, CLI surface) MUST have an ID, a semantic version, an owner, a list of producers and consumers, and a compatibility classification of each new version relative to the previous one (`compatible`, `additive`, `breaking`), computed mechanically where tooling exists. Published versions MUST be immutable. A breaking version MUST NOT be published without a recorded migration plan for every registered consumer.

#### SF-KNW-011 Contract change impact query

*Components:* C-CONTRACT, C-KG, C-CODEIDX · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

When a change modifies a contract, the factory MUST compute its impact set by query: code symbols that produce or consume it (code index), tests and acceptance criteria that reference it, ontology classes and graph bindings that type it, documentation generated from it, and registered downstream consumers. The impact set MUST be attached to the change, MUST feed the change-impact dimension of the risk vector (SF-GOV-002), and every element of it MUST be either updated in the same change or listed as a follow-up task in the plan.

#### SF-KNW-012 Atomic multi-artifact changes

*Components:* C-CONTRACT, C-MERGER, C-DOCSYNC · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test

A change to a contract and the artifacts in its "consistent-at-merge" set (§3) MUST merge as one unit: either all of them merge or none. Where artifacts live in different repositories, the factory MUST use a coordinated change (all candidates gated together, merged in dependency order, with automatic revert of earlier merges if a later one fails) and record it under one change ID.

## 3. Consistency semantics

Not every artifact can or should be updated in the same transaction. The factory MUST declare, per artifact type, which of two consistency classes applies.

| Class | Meaning | Artifact types (minimum) |
|---|---|---|
| **Consistent at merge** | The merge is refused unless the artifact agrees with the change | Contracts and their schemas; locked tests and the lock manifest; generated code from contracts; policy bundles referenced by the change; ontology tiers 3 and 4 when the component model changes; specification version referenced by the change |
| **Eventually consistent, bounded** | Updated after merge by a generator, within a staleness bound; staleness is visible | Knowledge graph instances; code index; rendered documentation and diagrams; capability registry rendering; session memory summaries |

#### SF-KNW-020 Declared consistency classes

*Components:* C-KG, C-DOCSYNC, C-CODEIDX · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The factory MUST publish a consistency table mapping every artifact type it produces to one of the two classes, with the generator responsible and, for eventually consistent artifacts, a staleness bound. Artifacts not in the table MUST be treated as consistent at merge.

#### SF-KNW-021 Staleness bounds and visibility

*Components:* C-KG, C-CODEIDX, C-DOCSYNC · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Eventually consistent artifacts MUST record the commit or ledger sequence number they reflect. Proposals for update lag SLOs: knowledge graph and code index p95 ≤ 10 min after merge; rendered documentation ≤ 1 h; capability registry rendering ≤ the next release. A query answered from a stale source MUST return the staleness alongside the answer; decisions that require fresh data (risk vector change impact, contract impact) MUST either wait for the index to reach the candidate's base commit or compute from source directly.

#### SF-KNW-022 Read-your-writes for planners and reviewers

*Components:* C-KG, C-PLANNER, C-REVIEW · *Nature:* module, role, service · *Level:* L4 · *Phase:* P3 · *Verify:* test

A planner or reviewer that queries the knowledge graph about a change MUST see a graph state that includes the change's base commit. If the graph lags, the query MUST block up to a bound (proposal 2 min) and then fail with `stale-index`, which MUST be recorded and MUST NOT be treated as "no impact".

## 4. Ontology, graph, code index and memory

#### SF-KNW-030 Ontology tiers generated and validated

*Components:* C-ONTO · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test

The ontology MUST have the four tiers of paper §5 (upper BFO subset, mid-level, domain, graph binding) plus shapes. Tiers 3, 4, shapes and instances MUST be generated from the canonical component model, never hand-edited; CI MUST check that regeneration produces no diff, that every tier-3 class reaches a BFO class by subclass reasoning, that every class and property has a label and definition, and that instance data conforms to the shapes.

#### SF-KNW-031 Competency questions as tests

*Components:* C-ONTO, C-KG · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The factory MUST maintain executable competency questions over its ontology and data, with expected answers, run in CI. At minimum they MUST distinguish components from executions (continuant versus occurrent), acceptance criteria from evidence (directive versus descriptive), and detect broken traceability chains from policy to component to verification execution to evidence to claim (GUIDANCE §2.5; `ontology/competency/`).

#### SF-KNW-032 Knowledge graph synchronized from sources of truth

*Components:* C-KG, C-ONTO, C-TELEMETRY · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The knowledge graph MUST be loadable entirely from sources of truth (component model, contract registry, specification store, ledger, code index) by an idempotent loader; it MUST NOT be the sole store of any fact. Graph labels and relationship types MUST come from the tier-4 binding. A periodic reconciliation (proposal: daily) MUST compare counts and digests between graph and sources and alert on divergence.

#### SF-KNW-033 Code index freshness and scope

*Components:* C-CODEIDX, C-AGENT · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The code index MUST record the commit it reflects per repository, MUST be rebuilt or incrementally updated on every merge, and MUST answer symbol, caller/callee and file-impact queries used by agents and by the risk vector. Agents SHOULD query the index before reading files. An index query that cannot be answered for the requested commit MUST say so rather than answer for another commit.

#### SF-KNW-034 Memory is context, never a verdict

*Components:* C-MEMORY, C-AGENT · *Nature:* artifact, service · *Level:* L3 · *Phase:* P0 · *Verify:* inspection

Session memory, journals and handoff records MAY inform an agent's context; they MUST be labelled `internal-untrusted` and MUST NOT be used as evidence for any gate result, review verdict, merge decision, SPI or level claim. Memory entries MUST record author identity and time, and memory written by one task's agent MUST NOT be readable by another task's agent unless the plan declares the dependency.

#### SF-KNW-035 Handoff before context loss

*Components:* C-MEMORY, C-ORCH · *Nature:* artifact, service · *Level:* L4 · *Phase:* P3 · *Verify:* test

Long-running agent sessions MUST write a handoff record (task state, decisions made, open questions, next step, digests of files touched) before context compaction or session end, so that a resumed or replacement agent does not repeat or contradict prior decisions. A task resumed without a handoff record MUST restart from its last gate-verified state.

#### SF-KNW-036 Capability registry with executed proofs

*Components:* C-CAPREG, C-CI · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Each capability claim in the registry MUST carry a proof command that CI executes; a claim's status MUST be `proven` only if its proof passed in the latest CI run for the relevant commit, and `unproven` otherwise. The registry MUST NOT be edited to mark a claim proven by hand. Assessment evidence that cites a capability MUST cite the CI run in which its proof passed (grade E1) or the ledger records in which it was used on real work (E2 or better).

## 5. The ledger

The ledger is the factory's evidence store. It must have four properties (LEVEL4-PLUS §11): append-only and tamper-evident; complete for the events the SPIs need; written by the components that own each verdict, not by the generator; and queryable through the ontology.

### 5.1 Required event types

| Event type | Writer (authorized component identity) | Key payload |
|---|---|---|
| `intent_received` | C-INTAKE | source, trust label, content digest |
| `spec_assessed`, `spec_approved` | C-SPECGATE; human for approval | clarity and validity results, criterion IDs |
| `plan_created` | C-PLANNER | plan ID, task IDs, budgets |
| `tests_synthesized`, `tests_locked` | C-TESTSYN, C-TESTLOCK | oracle provenance, lock digest |
| `task_dispatched`, `attempt` | C-ORCH | task, agent, model IDs, tokens, cost |
| `gate_result` | C-GATES (via CI) | gate, tier, verdict, findings |
| `review_verdict` | C-REVIEW harness | verdict, independence kind, confirmation |
| `merge_decision`, `merged` | C-POLICY decision service, C-MERGER | risk vector, prohibitions, action, mode |
| `release_packaged` | C-PACKAGER | artifact digests, attestation |
| `deploy_started`, `canary_verdict`, `rollback` | C-DEPLOY | step, metrics, outcome |
| `escalation_opened`, `escalation_resolved`, `human_action` | C-ORCH queue; human identity | reason, SLA, decision |
| `controlplane_action` | C-KILL | per `control-plane-action.schema.json` |
| `seal_check`, `config_change` | C-SELFGUARD | digests, outcome |
| `defect_linked` | C-DEPLOY incident linkage, or human | change ID, category, detection time |
| `seeded_result`, `drill` | C-EVAL | corpus item, outcome |
| `evolution_proposal`, `evolution_decision` | C-EVOLVE; sealed evaluator | change, held-out result |
| `level_claim` | Assurance service; human signature | claim, decision |
| `checkpoint` | Ledger service | Merkle root, anchor reference |

#### SF-LED-001 Append-only, hash-chained, tamper-evident ledger

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/ledger.py::Ledger; tests/test_ledger_cli.py::test_ledger_deterministic

The ledger MUST be append-only: no update or delete operation MUST exist in its write interface. Each event MUST carry `seq` (strictly increasing per ledger stream, no gaps), `prev_hash` (hash of the previous event), `payload_digest` and `hash` (over the canonical serialization of the event excluding `hash` and `signature`), per `ledger-event.schema.json`. At L4 and above, the ledger MUST additionally maintain a Merkle tree over events and publish signed checkpoints (root, size, time) at least hourly (proposal) to at least one store outside the factory's write path (a transparency log, a separate account's object store with write-once retention, or a witness service), so that truncation or rewriting after a checkpoint is detectable [R105]. Canonical serialization MUST be specified (sorted keys, no insignificant whitespace, UTF-8) so independent verifiers compute the same hashes.

#### SF-LED-002 Verdicts written only by their owning components

*Components:* C-TELEMETRY, C-GATES, C-POLICY, C-DEPLOY · *Nature:* artifact, module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Each ledger event type MUST have an allowlist of writer identities (table in §5.1). Gate results MUST be written only by the gate runner identity, merge decisions only by the policy decision service, deploy and canary verdicts only by the deploy controller, and control-plane actions only by the control plane. The generator (agent runtime and its sandbox) MUST NOT be able to write any verdict type; it MAY write `attempt` claims, which MUST NOT be counted as evidence. The ledger service MUST reject events from unauthorized identities and record the rejection.

#### SF-LED-003 Signed events

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* test

At L4 and above, every event MUST be signed by the writer's workload identity (`signature.alg`, `signature.key_id`, `signature.sig`) with short-lived keys bound to that identity, and verifiers MUST check the signature and that the key's identity is on the event type's writer allowlist.

#### SF-LED-004 Completeness for SPIs

*Components:* C-TELEMETRY, C-ORCH · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Every round MUST run a completeness check: for each work item, the expected event sequence (intake through merge or rejection; release through deploy outcome where applicable) MUST be present, with no orphan references (a merge whose gate results are missing, a deploy whose release is missing). The share of complete work items MUST be 100% for items counted in any SPI; incomplete items MUST be excluded from SPI numerators and denominators and reported. Stage 0 exit (chapter 12) requires one full round with no incomplete items.

#### SF-LED-005 Human actions are first-class events

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_ledger_cli.py::test_ledger_content

Every human approval, denial, edit, override, escalation resolution and unfreeze MUST be recorded as a `human_action` (or the specific type) with the human's authenticated identity, the item, the decision, the time and the evidence shown to them. The intervention rate and mean autonomous run length (paper §10.1) MUST be computable from these events alone.

#### SF-LED-006 Retention and access

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P3 · *Verify:* inspection

Ledger events and checkpoints MUST be retained for at least the longer of: the life of any deployed artifact they describe plus one year, and any regulatory requirement (proposal default: 7 years for decision events, 1 year for high-volume attempt telemetry, which MAY be summarized with digests preserved). Personal data in payloads MUST be minimized; where erasure is legally required, payloads MUST be stored separately and referenced by digest so that erasure does not break the hash chain.

#### SF-LED-007 SPIs are named, versioned queries

*Components:* C-TELEMETRY, C-ONTO, C-KG · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

Each SPI used in an assurance case MUST be defined as a named query with a version and a digest of its text, over the ledger data typed by the ontology (for example, "criteria with no descriptive evidence record of a pass", competency question CQ2). The query definitions MUST be part of the sealed constitution (SF-GOV-010), evidence records MUST cite the query ID, version and digest, and the ledger range (first and last `seq`, checkpoint hash) they were evaluated over. A change to a query's text is a new version and MUST NOT be applied to a round already under way.

#### SF-LED-008 Independent verification of the ledger

*Components:* C-TELEMETRY, C-EVAL · *Nature:* artifact, module · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

A verifier that does not share code or credentials with the ledger writer MUST, at least once per round, recompute the hash chain and Merkle roots from raw events, compare them with the externally anchored checkpoints, and check writer identities against allowlists. Its report MUST be an evidence record for goal G5 (the evidence is genuine). A tamper drill (an attempted edit of a past event in a test copy) SHOULD be run each round to show the verifier detects it.

#### SF-LED-009 Provenance of evidence records

*Components:* C-TELEMETRY, C-EVAL · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every evidence record (`evidence-record.schema.json`) MUST name the component and execution (ledger event ID) that produced it, the criteria, components or claims it is about, and the ledger range it covers. Evidence with no producing execution MUST be graded E0 and MUST NOT support any claim (competency question CQ3b detects such claims). Rates in evidence records MUST carry the counts (k, n), the interval method and the bounds, never a bare point estimate.

#### SF-LED-010 Clock and ordering

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* test

Event timestamps MUST come from a synchronized clock with bounded skew (proposal ≤ 100 ms across writers) and MUST be recorded in RFC 3339 UTC. Ordering for SPI computation MUST use `seq` within a stream and checkpoint order across streams, not wall-clock time alone. A writer whose clock skew exceeds the bound MUST be refused until corrected.

## 6. Failure modes and handling

| Failure | Detection | Handling | Requirement |
|---|---|---|---|
| Ledger write fails | Writer error | Fail the decision closed (no unrecorded merge, release or deploy); retry with idempotency key | SF-LED-001, SF-REL-005 |
| Chain break or checkpoint mismatch | Verifier | Freeze affected domains; SPIs over range unknown; restore | SF-LED-008, SF-SEC-070 |
| Unauthorized writer | Allowlist check | Reject event; security event | SF-LED-002 |
| Incomplete work-item trace | Completeness check | Exclude from SPIs; report; fix instrumentation | SF-LED-004 |
| Stale index during risk computation | Commit mismatch | Wait or compute from source; never assume no impact | SF-KNW-021, SF-KNW-022 |
| Breaking contract without consumer plan | Registry check | Refuse publication | SF-KNW-010 |
| Graph diverges from sources | Reconciliation | Rebuild from sources; alert | SF-KNW-032 |
| Capability claimed but proof failing | CI proof run | Mark unproven; docs drop the claim | SF-KNW-036 |
| Memory cited as evidence | Evidence provenance check | Grade E0; claim unsupported | SF-KNW-034, SF-LED-009 |

## 7. Open issues

1. Joint versioning across repositories needs a coordinated-change mechanism that many hosting platforms do not provide natively; SF-KNW-012 may require a custom merge coordinator.
2. External anchoring proves the ledger was not rewritten after a checkpoint, not that events were truthful when written; truthfulness rests on SF-LED-002 and the integrity of writer identities.
3. The ontology describes the factory's structure well; whether agents use it at run time enough to justify its cost is open (paper §9 found it rarely queried).
4. Retention against erasure obligations: the split-payload design keeps the chain intact but complicates independent verification of erased events.
