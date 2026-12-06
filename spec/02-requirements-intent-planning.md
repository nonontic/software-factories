# 02. Requirements: intent, specification and planning

This chapter specifies the two stages where work enters the factory and is turned into ordered, bounded tasks: **intent and specification** (group G-INT) and **planning and orchestration** (group G-PLN).

| Component | Nature | Role in this chapter |
|---|---|---|
| C-INTAKE Intent Intake | module | Normalizes issues, briefs, prompts and signals into intent records |
| C-SPECGATE Specification Gate | module | Assesses clarity and validity as separate results; rejects or accepts |
| C-CONTRACT Contract & Schema Registry | artifact | Versioned interface contracts; breaking-change detection |
| C-PLANNER Planner | module | Builds a task DAG bound to criteria, verify commands and budgets |
| C-ORCH Swarm Orchestrator | service | Dispatches tasks, races candidates, manages leases and retries |
| C-ROUTER Model Router | module | Chooses model tier and effort; records every decision |
| C-BUDGET Budget Governor | module | Enforces token, time, call and money budgets |

It implements [GUIDANCE](../docs/GUIDANCE.md) §2.6 (clarity is not validity), §2.12 (contracts versioned with everything else) and §2.14 (intent governance at Level 5), and the planning parts of paper Table 1. Intent is the last stage a factory automates, because intent is what a factory cannot manufacture for itself (paper §3.4).

## 1. Intake

Intake is the first trust boundary. Everything that arrives from an issue tracker, a document, a chat prompt or an operating signal is data written by someone the factory does not control. Intake's job is to make that explicit, not to interpret it.

#### SF-INT-001 Every input becomes an intent record with a trust label

*Components:* C-INTAKE · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Intent Intake MUST normalize every input, whatever its source, into one intent record that validates against `schemas/intent.schema.json`, with at least `intent_id`, `source` (one of `issue`, `brief`, `prompt`, `signal`, `charter-derived`), `trust` (`trusted` or `untrusted`), `domain`, `title`, `body`, `constraints` and `received_at`. An input that cannot be normalized MUST be rejected with a recorded reason and MUST NOT reach the Specification Gate. The `trust` label MUST default to `untrusted`; it MAY be `trusted` only when the content was authored by an authenticated principal holding the intent-author role for the domain (chapter 08) and was not merged with third-party text. Content labelled `untrusted` MUST NOT be passed to any component that holds write, network or credential capabilities except through the quarantined parsing path of chapter 05 §6.

#### SF-INT-002 Intake records its receipt in the ledger

*Components:* C-INTAKE, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Intake MUST write an `intent_received` event (SF-LED-001) carrying the intent record's digest, source, trust label and domain before any downstream processing. Rejections MUST be recorded as `intent_rejected` with a machine-readable reason code (`unparseable`, `no-domain`, `out-of-charter`, `duplicate`, `rate-limited`, `unauthenticated`).

#### SF-INT-003 Deduplication and idempotent intake

*Components:* C-INTAKE · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Intake MUST compute a content key from the normalized `source`, external reference and body digest, and MUST treat a resubmission with the same key as the same intent (returning the existing `intent_id`). Near-duplicates (for example, the same issue edited) MUST be linked as revisions of the earlier intent rather than creating parallel work. Re-delivery of the same event by an upstream tracker MUST NOT create a second work item.

#### SF-INT-004 Rate limits and admission control

*Components:* C-INTAKE, C-BUDGET · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Intake MUST enforce a per-source and per-domain admission rate (for example 50 intents per hour per domain (proposal)), and MUST queue rather than drop intents over the rate. When the domain's run budget for the period is exhausted, new intents MUST be held in `queued` and an escalation MUST be raised if the queue age exceeds the domain's service level. A flood from one source MUST NOT starve others.

#### SF-INT-005 Domain and charter binding

*Components:* C-INTAKE, C-STANDARDS · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every intent MUST be bound to exactly one domain and to the charter version (`charter_ref`) in force at receipt. An intent that falls outside every domain's authorization envelope MUST be rejected as `out-of-charter` at L5 and escalated to a human at L3 and L4. Domain assignment MUST be deterministic given the intent and the charter, and the rule that assigned it MUST be recorded.

## 2. The Specification Gate: clarity and validity

A specification can be unambiguous and still wrong. The gate therefore produces two results that are recorded separately and never merged into one score.

| Result | Question | Checks | Sample |
|---|---|---|---|
| Clarity | Can this be turned into unambiguous tests? | criteria present, well formed, no duplicate or conflicting questions, ambiguity score at or below limit | `SpecGate.check` |
| Validity: consistency | Does the spec contradict itself? | same input with different expected outputs; duplicate criterion ids | `check_validity` |
| Validity: completeness | Does it cover what the intent asks? | every constraint and stated behaviour in the intent maps to at least one criterion; error and boundary cases present | not in sample |
| Validity: conflict | Does it contradict other systems? | criteria against the Contract & Schema Registry and dependent consumers | not in sample |
| Validity: grounding | Does it fit the operational environment? | referenced interfaces, data, limits and configurations exist in the target environment | not in sample |

#### SF-INT-006 Criteria have stable identifiers

*Components:* C-SPECGATE · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/spec.py::Spec; tests/test_provenance_control.py::test_explicit_criterion_id_used

Each acceptance criterion in `schemas/spec.schema.json` MUST carry an `id` of the form `AC-###`, unique within the specification and stable across versions of it: a criterion whose meaning changes MUST receive a new id, and the old id MUST be marked superseded, never reused. Each criterion MUST declare a `kind` (`example`, `property`, `metamorphic`, `differential`, `formal`, `nonfunctional`) and MAY carry `risk_tags` (for example `auth`, `data-deletion`, `concurrency`) that later drive oracle requirements (chapter 04 §3).

#### SF-INT-007 Clarity assessment

*Components:* C-SPECGATE · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/spec.py::SpecGate; tests/test_spec_planner.py::test_gate_rejects_conflict

The Specification Gate MUST compute an ambiguity score in [0, 1] and a list of issues, and MUST reject a specification with no criteria, an empty title, invalid or unserializable criteria, duplicate questions or conflicting expected answers. The clarity result MUST be recorded as `clarity{ambiguity, max_ambiguity, accepted, issues}`. The maximum ambiguity MUST be a sealed policy value (default 0.25 (proposal)).

#### SF-INT-008 Validity assessment is separate from clarity

*Components:* C-SPECGATE · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/spec.py::check_validity; tests/test_provenance_control.py::test_clarity_and_validity_are_separate_results

The gate MUST record validity as its own result `validity{valid, checks[]}` with one entry per check kind (`consistency`, `completeness`, `conflict`, `grounding`), each with `result` `pass`, `fail` or `not-run`. A check that did not run MUST be recorded as `not-run`, never as `pass`. A specification is `accepted` only if clarity is accepted and no validity check is `fail`. At L3 the consistency check MUST run; the others SHOULD run.

#### SF-INT-009 Completeness, conflict and grounding checks at Level 4

*Components:* C-SPECGATE, C-CONTRACT, C-KG · *Nature:* artifact, module, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

At L4 all four validity checks MUST run on the normal path. Completeness MUST trace each constraint in the intent record to at least one criterion and flag criteria-free constraints. Conflict MUST query the Contract & Schema Registry and the Knowledge Graph for consumers of every contract the specification touches, and MUST fail if a criterion contradicts a published contract version that a consumer depends on without a declared breaking change (SF-INT-014). Grounding MUST resolve every referenced interface, configuration key and data source against the target environment's inventory and fail on unresolved references.

#### SF-INT-010 Specification state machine

*Components:* C-SPECGATE, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test

A specification MUST move only through these states, each transition written to the ledger with actor and reason:

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> assessed: gate runs
  assessed --> rejected: clarity or validity fails
  assessed --> accepted: both pass
  rejected --> draft: revised (new version)
  accepted --> approved: sign-off per level
  approved --> superseded: new version approved
  accepted --> superseded
```

A transition not in this diagram MUST be refused. Only `approved` specifications MAY feed the Planner and the Test Synthesizer. Editing an `approved` specification MUST create a new version in `draft`; the approved version is immutable.

#### SF-INT-011 Who may approve, by level

*Components:* C-SPECGATE, C-POLICY · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

The `accepted -> approved` transition MUST be performed by: at L3, a human with the spec-approver role for the domain; at L4, the gate automatically unless the gate flags an exception (ambiguity above a lower review threshold, any `not-run` validity check, any criterion with a prohibited-area risk tag, or a contract conflict), in which case a human; at L5, the gate automatically for charter-derived intents inside the authorization envelope, with every exception escalated. The policy engine MUST enforce the role check; the generator MUST NOT be able to approve a specification.

#### SF-INT-012 Exception flags at Level 4

*Components:* C-SPECGATE · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

At L4 the gate MUST raise an exception (escalate to a human) on any of: ambiguity above 0.10 (proposal); any validity check `fail` or `not-run`; a criterion tagged with a hard-prohibition area (SF-GOV-001); a breaking contract change; an intent labelled `untrusted` whose criteria were derived without human authorship. The exception record MUST state which flag fired.

#### SF-INT-013 Charter-derived intent and ambiguous canary specifications

*Components:* C-INTAKE, C-SPECGATE · *Nature:* module · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

At L5, where specifications are derived from the charter and operating signals (error rates, cost, user feedback), the factory MUST inject deliberately ambiguous or invalid canary specifications, drawn from a sealed set owned outside the factory, at a fixed rate, and every one MUST be escalated rather than approved. At least 29 canary specifications per evaluation period (a 10% upper bound on missed escalations when none is missed) (proposal) MUST be used before a promotion decision. A canary specification that reaches `approved` is a breach that demotes the domain (chapter 10).

Rationale: no method validates machine-derived intent without humans; canaries test that the factory and its governors catch what they should [R101, R102].

## 3. Contract & Schema Registry

#### SF-INT-014 Versioned contracts with breaking-change detection

*Components:* C-CONTRACT · *Nature:* artifact · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every interface contract (API shape, event schema, file format, database schema) that a task produces or consumes MUST be stored in the registry with an identifier, a semantic version and a content digest. A new version MUST be classified mechanically as `compatible` or `breaking` by comparing it with its predecessor (removed or renamed fields, narrowed types, newly required fields, changed semantics flagged by the author). A breaking change MUST increment the major version and MUST list the affected consumers known to the Knowledge Graph.

#### SF-INT-015 Specifications pin contract versions

*Components:* C-CONTRACT, C-SPECGATE · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

A specification MUST reference every contract it touches by `{id, version, digest}`. A digest that does not match the registry MUST fail grounding. A deployment MUST be traceable to the exact contract versions it was accepted against (chapter 07).

#### SF-INT-016 Breaking changes escalate

*Components:* C-CONTRACT, C-POLICY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

A breaking contract change MUST NOT be approved without a human at L3 and L4. At L5 it MAY proceed only if the charter authorizes breaking changes for that contract and every affected consumer is in the same domain and covered by the same plan.

## 4. Planning

#### SF-PLN-001 The plan is an acyclic task DAG

*Components:* C-PLANNER · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/planner.py::Plan; tests/test_spec_planner.py::test_cycle_rejected

The Planner MUST emit a plan validating against `schemas/plan.schema.json`. Task ids MUST be unique; every dependency MUST name an existing task; the graph MUST be acyclic, and a cycle MUST be rejected with the set of tasks involved. The topological order MUST be deterministic, with ties broken by a stable rule (for example lexicographic task id), so that the same specification yields the same plan.

#### SF-PLN-002 Every task is bound to criteria, a verify command, a scope and a budget

*Components:* C-PLANNER · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/planner.py::plan_for_spec

Each generation task MUST carry `criteria_ids` (non-empty, each an approved criterion of the spec), `verify_command` (the exact command the gates will run), `files_scope` (the paths the task may modify), `interfaces` (contract ids it produces or consumes) and `budget{tokens, seconds, attempts, money}`. Test synthesis and lock tasks MUST precede every generation task. Every approved criterion MUST be covered by at least one task; an uncovered criterion MUST fail the plan.

#### SF-PLN-003 Plan checking

*Components:* C-PLANNER, C-REVIEW · *Nature:* module, role · *Level:* L3 · *Phase:* P1 · *Verify:* test

A plan checker distinct from the Planner (fresh context at least) MUST verify, before dispatch: criteria coverage, disjoint or explicitly ordered `files_scope` for tasks that can run in parallel, that every `verify_command` exists in the gate catalogue, and that the sum of task budgets does not exceed the run budget. At L3 a human approves the checked plan; at L4 and above approval is automatic unless the checker fails, in which case the plan is re-planned once and then escalated.

#### SF-PLN-004 Tasks sized to the high-reliability horizon

*Components:* C-PLANNER, C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The Planner MUST size tasks so that each is within the domain's measured 80%-success horizon for the configured models (not the 50% horizon), using the Evaluation Harness's per-domain measurement. The fraction of tasks that exceed their budget MUST be reported each round as a planning SPI; above 15% (proposal) the domain MUST re-baseline its sizing before the next round.

Rationale: the 80% horizon is several times shorter than the 50% horizon and the gap is not closing [R72, R73].

#### SF-PLN-005 Re-planning is bounded and recorded

*Components:* C-PLANNER, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P3 · *Verify:* test

The Planner MAY re-plan when a task fails repeatedly or its scope proves wrong, at most twice per run (proposal). Each re-plan MUST produce a new plan version linked to its predecessor, MUST NOT drop criteria, and MUST be recorded. A third re-plan MUST escalate at L4; at L5 it MUST abandon the work item with a recorded reason.

## 5. Orchestration

#### SF-PLN-006 Durable work queue with leases

*Components:* C-ORCH · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The Swarm Orchestrator MUST hold tasks in a durable queue. A dispatched task MUST be leased to one worker with a lease duration and heartbeat (for example heartbeat every 30 s, lease 120 s (proposal)); a lease that expires without heartbeat MUST return the task to the queue. Task states MUST be `queued`, `leased`, `running`, `succeeded`, `failed`, `escalated`, `cancelled`, with transitions recorded.

#### SF-PLN-007 At-least-once dispatch with idempotent effects

*Components:* C-ORCH · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Dispatch MAY deliver a task more than once; every task attempt MUST carry an idempotency key (`run_id`, `task_id`, `attempt`) and every side effect (branch creation, gate submission, ledger write) MUST be deduplicated by that key, so that a redelivered task produces no second merge candidate and no duplicate ledger verdict.

#### SF-PLN-008 Candidate racing

*Components:* C-ORCH, C-AGENT · *Nature:* service · *Level:* L4 · *Phase:* P2 · *Verify:* test

The orchestrator MAY run N candidate generations for a task in parallel (for example N ≤ 3 (proposal)) and select a winner. Selection MUST use only gate verdicts and recorded metrics (never a candidate's self-assessment), MUST be deterministic given those inputs, and losers MUST be recorded with their verdicts. Racing MUST draw on the task budget, not add to it.

#### SF-PLN-009 Orchestrator honours the kill switch and freezes

*Components:* C-ORCH, C-KILL · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_factory.py::test_killswitch_mid_run_halts_l5

The orchestrator MUST check the halt state before every dispatch and every state transition, MUST stop dispatching within the control-plane SLO when halted (SF-CTL-001), and MUST NOT resume automatically when the halt is cleared; resumption is an explicit, recorded action.

#### SF-PLN-010 Early-failure detection

*Components:* C-ORCH, C-AGENT · *Nature:* service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The orchestrator MUST monitor each trajectory for early failure signals: repeated identical tool errors (3 in a row (proposal)), budget burn above 50% before the first gate submission (proposal), test churn, and edits outside `files_scope` attempted and denied. A trajectory matching a failure pattern MUST be stopped and escalated (L4) or abandoned (L5), not allowed to run to a confident wrong answer. The detector's precision and recall against later outcomes MUST be reported each round.

Rationale: coding-agent failures start early and surface late [R106].

## 6. Routing and budgets

#### SF-PLN-011 Every routing decision is recorded

*Components:* C-ROUTER, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

The Model Router MUST record, per task, the chosen provider, pinned model identifier, reasoning effort, the inputs to the decision and the rule or model that made it. A decision without a recorded model identifier MUST be refused by the orchestrator.

#### SF-PLN-012 Routing in the main loop, driven by outcomes

*Components:* C-ROUTER, C-ORCH, C-EVAL · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

At L4 the router MUST be on the normal dispatch path (not an optional tool) and its policy MUST be updated from recorded outcomes (gate pass rate, escape linkage, cost per accepted change) per task class. A routing policy update is a change subject to the gates and, if made by the Self-Evolution Engine, to the change-control plan (SF-EVO-001).

#### SF-PLN-013 Reviewer routing avoids same-family judgment

*Components:* C-ROUTER, C-REVIEW · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* test

When routing review tasks, the router MUST NOT assign a reviewer from the same model family as the generator as the sole reviewer. Where only one family is available, it MUST assign context- and method-independent review (chapter 04 §6) and record that model independence is absent.

Rationale: self-preference and correlated errors across models [R42, R44].

#### SF-PLN-014 Budgets per task and per run, enforced as a hard stop

*Components:* C-BUDGET · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/budget.py::Budget; tests/test_factory.py::test_token_budget

The Budget Governor MUST enforce limits on tokens, wall-clock seconds, model calls, attempts and money, per task and per run. Charges MUST be applied before the next call is permitted; a call that would exceed a limit MUST be refused, not completed and reconciled later. Exhaustion MUST end the attempt with a recorded reason naming the exhausted dimension.

#### SF-PLN-015 Exhaustion escalates at Level 4

*Components:* C-BUDGET, C-ORCH · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* test · *Sample:* tests/test_factory.py::test_budget_exhaustion_l4_escalates_and_human_rescues

At L4 budget exhaustion MUST open an escalation; a human MAY extend the budget once by a bounded amount, recorded as a human action. Escalations per work item MUST be capped (for example 2 (proposal)). At L5, exhaustion MUST fail the work item. Budget-overrun rate per domain MUST be reported each round.

#### SF-PLN-016 Budget limits are sealed policy

*Components:* C-BUDGET, C-SELFGUARD · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Per-domain budget ceilings MUST be sealed values (SF-GOV-010). Neither the generator nor the Self-Evolution Engine MAY raise them.

## 7. Failure modes and handling

| Failure | Detection | Handling |
|---|---|---|
| Prompt injection in an issue body | trust label `untrusted`; quarantine path | content never reaches a privileged agent unparsed (chapter 05) |
| Duplicate tracker delivery | content key | return existing intent (SF-INT-003) |
| Unambiguous but wrong spec | validity checks; at L5 canary specs | reject or escalate; record which check |
| Validity check could not run | `not-run` result | blocks automatic approval at L4 (SF-INT-012) |
| Contract drift | digest mismatch | grounding fails (SF-INT-015) |
| Plan cycle or uncovered criterion | planner validation | plan rejected; re-plan or escalate |
| Worker crash | lease expiry | requeue; idempotent effects (SF-PLN-007) |
| Runaway trajectory | early-failure detector, budget | stop and escalate (SF-PLN-010, SF-PLN-014) |
| Router choosing unpinned model | missing model id | dispatch refused (SF-PLN-011) |

## 8. Open issues

1. Completeness of a specification against intent is checked only syntactically (constraint coverage); semantic completeness still needs a human at L3 and L4. **[S]** for automation.
2. Grounding needs an environment inventory that many organizations do not have in machine-readable form.
3. The 80%-horizon measurement per domain is costly; how often it must be re-measured after a model change is open.
