# 09. Interfaces and data contracts

This chapter defines the records that pass between components. Each record type has a JSON Schema (draft 2020-12) in [`schemas/`](schemas/), at least one valid example in [`schemas/examples/`](schemas/examples/), and, for the invariants that matter most, a deliberately invalid example in [`schemas/examples/invalid/`](schemas/examples/invalid/) that the schema must reject. `scripts/check_spec.py` enforces all three.

The shapes reuse the reference implementation where it has one: the specification's criteria follow `minifactory.spec.Criterion` (function, inputs, expected, id), the risk vector follows `minifactory.risk.RiskVector`, gate results extend `minifactory.gates.GateResult` (name, passed, detail), control-plane actions follow `minifactory.controlplane.ControlPlane` (terminate, revoke_credentials, freeze_merges, freeze_deploys, rollback, halt), per-category false-pass results follow `minifactory.falsepass.CategoryResult` (n, k, Wilson interval, rule of three, "not measured" when n = 0), and the ledger generalizes `minifactory.ledger.Ledger` (seq, ts, event) with a hash chain and signatures.

## 1. Catalogue

| Schema | Record | Producer (writer) | Main consumers | Ontology class | Key invariants enforced by the schema |
|---|---|---|---|---|---|
| `common.schema.json` | shared `$defs` | — | all | — | ID formats, digest format, UTC timestamps, proportion with interval |
| `intent.schema.json` | Intent record | C-INTAKE | C-SPECGATE, C-ORCH | directive ICE | trust label required; charter-derived intents cite the charter; out-of-envelope intents carry the failed envelope check |
| `spec.schema.json` | Specification | C-SPECGATE (assessment), author | C-PLANNER, C-TESTSYN, C-CONTRACT | `mid:Specification` | clarity and validity are separate objects; `accepted`/`approved` requires both to pass; `approved` requires an approval; validity has four checks |
| `plan.schema.json` | Task DAG | C-PLANNER | C-ORCH, C-BUDGET | directive ICE | every `generate` task has criteria, verify command, file scope and budget |
| `test-lock-manifest.schema.json` | Lock | C-TESTSYN → C-TESTLOCK | C-GATES | directive ICE | every entry links ≥ 1 criterion (SF-VER-002); signed; kill-before-lock implies `mutants_killed ≥ 1` |
| `ledger-event.schema.json` | Ledger event | ledger endpoint on behalf of authorized components | everything that computes SPIs | `mid:LogRecord` | hash-chained; genesis rule; verdict event types written by components only (SF-LED-002) |
| `evidence-record.schema.json` | Evidence | C-EVAL, C-GATES, C-DEPLOY, assessors | assurance evaluator | `sf:EvidenceRecord` | points at the producing ledger event; E3 requires measurements and a ledger range; seeded runs carry per-category results and corpus digest |
| `gate-result.schema.json` | Gate execution result | gate runner (C-CI hosting C-GATES) | C-ORCH (feedback), C-POLICY | `sf:GateExecution` output | executor identity and image digest; lock and gate-config digests as inputs; skipped gates give a reason |
| `risk-vector.schema.json` | Risk vector | risk estimators | C-POLICY | descriptive ICE | six dimensions, each in [0, 1]; no aggregate field exists |
| `merge-decision.schema.json` | Merge decision | C-POLICY decision service | C-MERGER, assurance evaluator | descriptive ICE | prohibition hit ⇒ not auto-merge; failing dimension ⇒ not auto-merge; failed gates ⇒ reject; R3 ⇒ not auto-merge; shadow mode records the human decision |
| `control-plane-action.schema.json` | Control-plane action | control plane | ledger, drills, assurance | `mid:Act` record | external enforcement point; completed actions carry elapsed time and a verification probe; unfreeze needs a human initiator and a second approver |
| `assurance-claim.schema.json` | Assurance case | assurance evaluator | accountable owner, assessors | `sf:AssuranceClaim` | solution nodes cite a versioned query, threshold, bound used and evidence; defeaters have parents |
| `level-claim.schema.json` | Level claim, promotion, demotion, hold | assurance evaluator (demotion), accountable owner (promotion) | everyone | descriptive ICE | promotions and claims are never automatic and are signed by an accountable owner; automatic demotions name the breached SPI |
| `rater-assessment.schema.json` | Rater output | rater (human or agent) | consolidation script | descriptive ICE | blind; method from a fixed list; graded evidence; fraction capped at 0.9 |

## 2. Conventions

- **Identifiers.** Records use prefixed identifiers (`INT-`, `SPEC-`, `PLAN-`, `LOCK-`, `GATE-`, `MD-`, `CPA-`, `EV-`, `ASR-`, `LVL-`, `RUN-`, `CHG-`, `ROUND-`). Ledger events use ULIDs so that identifiers sort by creation time. Acceptance criteria use `AC-NNN`, stable within a specification lineage: a criterion keeps its ID across spec versions while its meaning is unchanged, and gets a new ID when its meaning changes.
- **Digests.** `sha256:` followed by 64 lowercase hex characters, computed over the canonical serialization (below) for JSON records and over raw bytes for files.
- **Canonical serialization.** UTF-8, keys sorted, no insignificant whitespace, numbers in shortest round-trip form (RFC 8785 JSON Canonicalization Scheme). The reference implementation's `Ledger.dumps` (sorted keys, compact separators) is the same rule without the number normalization.
- **Time.** RFC 3339 in UTC with a `Z` suffix. Ordering within a ledger stream uses `seq`, never wall-clock time.
- **People.** Human principals are opaque identifiers (`principal-0193`) resolved through the organization's identity provider. Public records, examples and evidence never contain personal names, hostnames, repository names or file-system paths of a private estate.
- **Proportions.** Every rate is a `proportion` with `k`, `n`, the interval method and confidence. `n = 0` means *not measured*: the schema forbids a point estimate and requires `measured: false` (the invalid example `evidence-record.unmeasured-reported-as-zero.json` shows the error this prevents).

#### SF-IFC-001 Records conform to the published schemas

*Components:* C-CONTRACT, C-GATES, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every record of a type listed in §1 that a component writes MUST validate against the schema version it declares in `schema_version` before it is persisted or sent. A component that receives a record which does not validate MUST reject it, record a `ledger_write_rejected` or equivalent error event with the validation errors, and MUST NOT act on it. Validation MUST happen at the writer and at the ledger endpoint (defence in depth).

#### SF-IFC-002 Schemas are versioned contracts

*Components:* C-CONTRACT, C-KG · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The schemas in this chapter MUST be registered in the Contract & Schema Registry as contracts with semantic versions. A new version MUST be classified as compatible (no change to validation outcome for any existing valid record), additive (new optional fields) or breaking. Breaking changes MUST NOT be deployed while any ledger stream still has open rounds written under the old version, and MUST ship with a migration or dual-read period. Readers MUST accept every non-breaking version of the same major version.

#### SF-IFC-003 Canonical serialization and digests

*Components:* C-TELEMETRY, C-TESTLOCK · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/ledger.py::Ledger; src/minifactory/testlock.py::TestLock; tests/test_tests_gates.py::test_lock_json_stable

All digests over JSON records MUST be computed over the canonical serialization of §2, excluding the fields that carry the digest and the signature. An independent verifier given the records and the public keys MUST be able to recompute every `hash`, `payload_digest`, `manifest_digest` and the ledger chain without access to the factory's code; the factory MUST ship such a verifier and run it in CI against a sample ledger.

#### SF-IFC-004 Invariants that schemas cannot express are checked in code

*Components:* C-GATES, C-PLANNER, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/planner.py::Plan; tests/test_spec_planner.py::test_cycle_rejected

Each record type MUST have a validator that enforces, after schema validation, the invariants listed for it in §3 that JSON Schema cannot express (acyclicity of the plan, `seq` contiguity and `prev_hash` linkage of ledger events, that every criterion ID referenced by a lock entry exists in the referenced spec version, that SPRT numbers are consistent with the stated boundaries). A record failing these checks MUST be treated as a record failing schema validation (SF-IFC-001).

## 3. Record semantics

### 3.1 Intent

An intent is the normalized form of whatever arrived: an issue, a brief, a prompt, an operating signal, or (at L5) an intent derived from the charter. The `trust` field is the most important one: `untrusted` content may reach agents that hold write or network capabilities only through the quarantine parser of chapter 05, which returns typed values, never free text instructions. Status transitions: `received → duplicate | out-of-envelope | queued → specified | withdrawn`. Out-of-envelope intents always escalate.

### 3.2 Specification

Status machine (who may perform each transition at each level is in chapter 02):

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> assessed: spec gate runs clarity and validity
  assessed --> rejected: clarity or validity fails
  assessed --> accepted: both pass
  accepted --> approved: human sign-off (L3), policy or exception sign-off (L4), charter policy (L5)
  rejected --> draft: revised (new version)
  approved --> superseded: new version approved
  superseded --> [*]
```

Invariants: `accepted` and `approved` require `clarity.accepted = true` and `validity.valid = true` (schema); `validity.checks` contains one entry for each of consistency, completeness, conflict and grounding, each `pass`, `fail` or `not-run` (code); a `not-run` grounding check is permitted at L3 and MUST be recorded as residual doubt; criterion IDs are unique within a version (code; `minifactory.spec.check_validity`).

### 3.3 Plan

Invariants (code): task IDs unique; every dependency exists; the graph is acyclic; `order` is the deterministic topological order with lexicographic tie-breaking (`minifactory.planner.Plan`); every criterion of the spec is covered by at least one `generate` task; file scopes of tasks that may run concurrently do not overlap unless the plan declares a merge task.

### 3.4 Test lock manifest

Invariants (code): every `criterion_ids` entry exists in `spec_ref`; every file under the test root is either in the manifest or explicitly excluded by the gate configuration (an unlisted test file is a failure, not an addition); `manifest_digest` is the digest of the canonical manifest without `manifest_digest` and `signature`; the signature verifies against the test-lock signer identity, which is not the generator's.

### 3.5 Ledger event

The chain rule: event *n* carries `prev_hash` = `hash` of event *n − 1* in the same stream; event 1 carries `sha256:genesis`. Verdict event types (`gate_result`, `review_verdict`, `merge_decision`, `canary_verdict`, `seal_check`) MUST have `actor.kind = component` (schema) and an actor identity on that type's writer allowlist (code; chapter 07 §5.1). The invalid example `ledger-event.verdict-by-agent.json` shows a gate result written by an agent, which the schema rejects.

### 3.6 Evidence record

An evidence record is descriptive: it reports what an execution observed. It MUST point at the ledger event of that execution (`produced_by.ledger_event_id`); an evidence record without an execution behind it is the broken chain of competency question CQ3 ([`ontology/competency/`](../ontology/competency/README.md)) and MUST NOT support a claim. Grade E3 records MUST carry measurements and the ledger range they were computed over.

### 3.7 Gate result

`verdict = error` on a blocking gate counts as failure. `feedback` returns to the repair loop and MUST NOT include locked test bodies, hidden mutants or held-out data (chapter 04).

### 3.8 Risk vector and merge decision

The vector has six fields and deliberately no aggregate. The merge decision records the thresholds in force, which prohibitions were hit (evaluated first), which dimensions failed and against which limit, the reversibility class, the action, and (in shadow mode) the human's decision and whether it agreed. Disagreements between shadow decisions and humans are primary data for promotion (chapter 10).

```mermaid
flowchart TD
  A[Change with gates passed?] -->|no| R[reject]
  A -->|yes| P{Any hard prohibition?}
  P -->|yes| E[escalate]
  P -->|no| V{Any dimension outside its own threshold?}
  V -->|yes| E
  V -->|no| X{Reversibility R3?}
  X -->|yes| E
  X -->|no| M{Mode}
  M -->|shadow| S[record would-merge; human decides]
  M -->|authority| AM[auto-merge]
```

*Figure 09-1. Merge decision order. Every branch is a separate test in the policy's suite.*

### 3.9 Control-plane action

`halt` is recorded as a parent action whose children are `terminate`, `revoke_credentials`, `freeze_merges`, `freeze_deploys` and (when releases are in flight) `rollback`, each with its own enforcement point, elapsed time and verification probe (for example, "attempt a repository write with a token issued before the halt" must return `blocked`). `unfreeze` is never automatic.

### 3.10 Assurance claim and level claim

An assurance claim is a GSN tree serialized as a flat node list with parent links. A solution node names a query (`Q-...`) and version, the SPI, the comparator and threshold, whether the point, upper or lower bound is compared, the observed proportion and the evidence records. A level claim record states a decision (claim, promotion, demotion, hold), the stages, the basis (assurance claim, rounds, SPI results), the sequential test state where one is used, the configuration it is valid for and the changes that expire it.

### 3.11 Rater assessment

The rater format of [`model/RUBRIC.md`](../model/RUBRIC.md), extended with the checklist answers of chapter 10 §5.1 so that disagreements can be traced to individual checklist items.

## 4. Transport and error handling

#### SF-IFC-005 Records travel through the ledger or authenticated APIs only

*Components:* C-ORCH, C-POLICY, C-TELEMETRY · *Nature:* artifact, policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Records of §1 MUST be exchanged either as ledger events or over authenticated, authorized APIs whose caller identity is recorded. Records MUST NOT be passed through the generator's context, workspace or sandbox file system as the channel by which a verdict reaches its consumer (a generator can read a gate result as feedback; it cannot be the courier of the gate result to the merge policy).

#### SF-IFC-006 Idempotent writes and replay

*Components:* C-ORCH, C-TELEMETRY · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every write of a record MUST carry its record identifier as an idempotency key; a repeated write with the same identifier and the same digest MUST succeed without creating a second record, and a repeated write with the same identifier and a different digest MUST be rejected and recorded as an integrity error. Consumers MUST be able to rebuild their state by replaying the ledger from a checkpoint, and a replay test MUST run per release.

#### SF-IFC-007 Errors are typed and recorded

*Components:* C-GATES, C-ORCH, C-POLICY · *Nature:* module, policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Interface errors MUST be returned as typed errors with a stable code from a closed set (`invalid-record`, `unauthorized-writer`, `unknown-reference`, `integrity-mismatch`, `frozen`, `budget-exhausted`, `dependency-unavailable`, `internal`) and recorded in the ledger. A consumer receiving `dependency-unavailable` from a trust anchor MUST fail closed (SF-ARC-014). Errors MUST NOT be converted into passes, defaults or empty results.

#### SF-IFC-008 Schema evolution is backward-checked against the corpus of past records

*Components:* C-CONTRACT, C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* test

Before a new schema version is registered, every record of that type in the retained ledger (or a stratified sample of at least 10,000 records, proposal) MUST be validated against it; a version that rejects a previously valid record MUST be classified as breaking. Examples in `schemas/examples/` MUST be updated in the same change.

#### SF-IFC-009 Examples and negative examples are part of the contract

*Components:* C-CONTRACT · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every schema MUST have at least one valid example, and every invariant that the schema enforces through a conditional (`if`/`then`) MUST have a negative example that the schema rejects. The check runs in the single verify command.

## 5. Failure modes and handling

| Failure | Effect if unhandled | Control |
|---|---|---|
| A component writes a record that does not validate | Downstream acts on garbage; SPIs wrong | SF-IFC-001 (reject at writer and endpoint) |
| Two writers serialize the same record differently | Hash chain breaks or, worse, verifies inconsistently | SF-IFC-003 (canonical form, independent verifier) |
| A plan contains a cycle or an uncovered criterion | Deadlock or untested behaviour | SF-IFC-004 |
| A generator relays a forged gate result | Merge on a fabricated verdict | SF-IFC-005, SF-LED-002 |
| Retries create duplicate merges | Double application of changes | SF-IFC-006 |
| An unmeasured category reported as 0% | False confidence in a gate | `proportion` invariant; negative example |
| A schema change silently invalidates history | Past evidence unreadable; claims unverifiable | SF-IFC-002, SF-IFC-008 |

## 6. Open issues

1. SACM serialization of the assurance case is not specified; the flat GSN node list maps to it, but a conformance profile is future work.
2. The schemas carry no internationalization; free-text fields are assumed to be English.
3. Large payloads (transcripts, SBOMs) are referenced by digest and URI; the retention and access policy for them is in chapter 07, not here.
