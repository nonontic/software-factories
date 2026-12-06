# 06. Requirements: integration, release and operations

This chapter specifies how verified work reaches users and how the factory keeps a non-zero escape rate tolerable. It covers the **Integration & Release** group and the escalation path:

| Component | Nature | Role in this chapter |
|---|---|---|
| C-MERGER Worktree Merger | module | Integrates candidates; the only writer to protected branches |
| C-CI CI Runners | service | Replays gates on disposable runners; hardened build |
| C-PACKAGER Release Packager | module | Versioned, signed artifacts with provenance |
| C-DOCSYNC Documentation Sync | module | Regenerated facts, docs and diagrams with a drift check |
| C-DEPLOY Deployment & Operations | module | Canary, analysis, automatic rollback, incident handling |
| C-REVIEW Independent Review Agents | role | Checks the integrated result at merge |
| C-TELEMETRY Telemetry & Ledger | artifact | Records every decision; computes DORA metrics by origin |

It implements the release-stage column of paper Table 1 (Level 4: canary and automatic rollback, human on escalation; Level 5: automatic, operated), WP5 and WP8 of paper §10, and LEVEL4-PLUS §6. The governing principle is **rollback before autonomy** [R64, R67]: no domain removes a human from merge or release until every change in it deploys through a canary with automated analysis and automatic rollback, and the rollback path has been exercised by drill. **[D]** for the practice at scale [R71]; **[P]** for its coupling to promotion.

## 1. Merge

The merger receives only gate-passing candidates (chapter 04) and a merge decision (chapter 08). It owns the integration, not the judgement.

### 1.1 Merge state machine (per candidate)

```mermaid
stateDiagram-v2
  [*] --> Queued: gates passed
  Queued --> Rebasing: head of queue
  Rebasing --> Conflict: textual or semantic conflict
  Conflict --> Rebasing: automatic resolution by agent (new candidate, re-gated)
  Conflict --> Rejected: resolution failed or touched locked files
  Rebasing --> Reverifying: clean integration
  Reverifying --> Rejected: any gate fails on integrated tree
  Reverifying --> Reviewing: gates pass on integrated tree
  Reviewing --> Deciding: review verdict recorded
  Deciding --> Escalated: policy action escalate
  Deciding --> Merged: policy auto-merge (authority mode) or human approval
  Escalated --> Merged: human approves
  Escalated --> Rejected: human rejects or SLA expiry policy
  Merged --> [*]
  Rejected --> [*]
```

#### SF-REL-001 No merge path bypasses the gates

*Components:* C-MERGER, C-GATES, C-KG · *Nature:* module, service · *Level:* L3 · *Phase:* P0 · *Verify:* analysis

Every path by which a change can reach a protected branch MUST pass through the layered verification gates and the merge component. This MUST be demonstrated in two ways: (a) structurally, by a graph query over the component model and the deployed configuration that finds no route from any generation component to the merge target that avoids `C-GATES` (paper §5.5, the "no verification path" query), run in CI on every change to the factory's configuration and required to return no rows; and (b) operationally, by repository-host branch protection that admits only the merger's identity (SF-SEC-015), with a weekly (proposal) audit that every commit on protected branches has a merge-decision or human-approval record in the ledger. Any commit without one MUST be treated as an incident.

#### SF-REL-002 Re-verify the integrated tree

*Components:* C-MERGER, C-GATES · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Gates MUST be re-run on the exact tree that will become the new head (the candidate rebased on or merged with the current head), not only on the candidate's original base. A merge queue SHOULD serialize or batch candidates so that the verified tree is the merged tree. A candidate whose integrated tree differs from the verified tree by any byte MUST NOT merge.

#### SF-REL-003 Conflict handling

*Components:* C-MERGER, C-AGENT · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

On conflict, the merger MUST either (a) reject the candidate with reason `conflict` and return the task to the orchestrator, or (b) dispatch a resolution task whose output is a new candidate that passes the full gate stack again. A resolution MUST NOT modify locked tests, the lock manifest, or files outside the union of the conflicting candidates' declared scopes; if it would, the candidate MUST be rejected. Semantic conflicts (both sides pass alone, the merge fails tests) MUST be recorded as such, because they measure planning quality (disjointness of task scopes).

#### SF-REL-004 Review checks the integration

*Components:* C-REVIEW, C-MERGER · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* test

At L4 and above, independent review MUST be a mandatory gate on the integrated change, with the reviewer's independence kind recorded (chapter 04). The review verdict (`approve`, `request-changes`, `defect-confirmed`, `inconclusive`) MUST be an input to the merge decision; a `defect-confirmed` verdict (finding backed by a failing test or counterexample) MUST block merge; an unconfirmed finding MUST raise the verification-confidence dimension's concern but MAY NOT block on its own outside high-risk areas.

#### SF-REL-005 Merge record

*Components:* C-MERGER, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/ledger.py::Ledger

Each merge MUST write a `merged` ledger event referencing the merge-decision ID, the verified tree digest, the gate-result IDs, the review verdict IDs, the human approval (if any) and the resulting commit. A merge whose record cannot be written MUST be rolled back on the branch (fail closed: no unrecorded merges).

## 2. Continuous integration

#### SF-REL-010 CI replays the gates on disposable runners

*Components:* C-CI, C-VMRUN · *Nature:* service · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every candidate and every merge MUST be verified by CI runners that replay the full gate stack on a fresh, disposable runner, independent of any result produced on the author's machine or in the agent's sandbox. A gate that runs only on the author's machine is a claim, not a check (paper §4.1). The CI verdict, not a locally reported one, is the gate result of record.

#### SF-REL-011 Hermetic and pinned toolchains

*Components:* C-CI, C-BUILDNODE · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* analysis

Toolchains, interpreters, compilers, base images and test dependencies used by gates MUST be pinned by digest. Each round MUST include a determinism check: re-run a sample of gate executions (proposal: 5% of candidates, at least 20) on a different runner; any verdict difference MUST be recorded as a flaky or non-hermetic gate and the gate MUST be excluded from auto-merge decisions until fixed. A gate whose outcome depends on which host ran it is not an oracle (paper §8).

#### SF-REL-012 Flaky tests are quarantined, not retried into passing

*Components:* C-CI, C-GATES · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

A test that both passes and fails on the same tree MUST be marked flaky in the ledger. Retrying until green MUST NOT be used to produce a pass verdict for merge. A locked test that is flaky MUST escalate (it cannot be silently quarantined because it is part of the oracle); a non-locked flaky test MAY be quarantined by a recorded decision with an owner and expiry.

#### SF-REL-013 CI capacity and queueing

*Components:* C-CI, C-VMRUN, C-BUILDNODE · *Nature:* service · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

Unattended operation needs a queue with retry, failover and capacity accounting. The CI service MUST expose queue length and wait time; tasks on a failed runner MUST be retried on another with the same inputs (at most 2 retries, proposal); and the factory MUST report the share of rounds' items delayed by capacity. Queue wait time MUST NOT be counted as human intervention, and a halt in CI capacity MUST NOT cause the factory to fall back to unverified paths.

## 3. Packaging and documentation

#### SF-REL-020 Versioned, signed release

*Components:* C-PACKAGER · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/release.py::package; tests/test_factory.py::test_release_contents

Each release MUST have a unique semantic or monotonic version, a changelog generated from merged changes (each entry linking its merge-decision ID and work item), the test-lock manifest, the specification version, and an in-toto attestation and SBOM (SF-SUP-002, SF-SUP-005). Releases MUST be immutable once published; a correction is a new version.

#### SF-REL-021 Release record links the configuration

*Components:* C-PACKAGER, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

The `release_packaged` ledger event MUST carry the full configuration tuple (chapter 07) and the artifact digests, so that any deployed artifact can be traced to the exact specification, contract versions, lock digest, policy version and model identities it was accepted against.

#### SF-REL-022 Documentation regenerated with a drift check

*Components:* C-DOCSYNC, C-CAPREG · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Generated documentation (facts tables, command references, diagrams, capability lists) MUST be produced by generators from sources of truth, and CI MUST run each generator in a `--check` mode that fails when the committed output differs from a fresh generation. Capability statements in documentation MUST come from the capability registry, and only claims whose proof command passed in the release's CI run MAY be rendered as current.

#### SF-REL-023 Release notes state what is not verified

*Components:* C-PACKAGER, C-DOCSYNC · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Release notes MUST list, per change, the risk vector's failing or near-threshold dimensions, the reversibility class, any accepted residual risks, and whether the change was auto-merged or human-approved. This is the release-level form of GUIDANCE §2.15 (mark what is demonstrated).

## 4. Deployment

### 4.1 Deployment state machine (per release per environment)

```mermaid
stateDiagram-v2
  [*] --> Verifying: deploy requested
  Verifying --> Refused: signature/provenance/freeze check fails
  Verifying --> Canary: checks pass
  Canary --> Analyzing: canary slice receives traffic
  Analyzing --> Promoting: analysis pass
  Analyzing --> RollingBack: analysis fail
  Analyzing --> Escalated: inconclusive (L4) / extend (L5)
  Promoting --> Analyzing: next step (e.g. 1% -> 10% -> 50% -> 100%)
  Promoting --> Live: 100% and bake time passed
  RollingBack --> RolledBack: last known good restored and verified
  RollingBack --> Incident: rollback failed
  Escalated --> Promoting: human accepts
  Escalated --> RollingBack: human rejects or timeout
  Live --> RollingBack: post-deploy SLO breach within watch window
  RolledBack --> [*]
  Live --> [*]
  Refused --> [*]
  Incident --> [*]
```

#### SF-OPS-001 Reversibility classes

*Components:* C-DEPLOY, C-POLICY · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every change MUST be classified before merge into exactly one reversibility class, recorded in the merge decision (`reversibility_class`):

- **R1 traffic-routed:** rollback of traffic or binary restores the prior behaviour completely (stateless code, configuration behind a flag);
- **R2 stateful:** the change alters persistent state (schema migration, data backfill, cache format) and is reversible only by a reverse migration that has been tested on a production-like copy;
- **R3 external or irreversible:** the change has effects that cannot be undone (emails or payments sent, data deleted, external API contracts published, keys rotated).

At L4, policy merge MUST be permitted only for R1. At L5, R2 MAY be auto-merged only if the reverse migration has passed a test in the same round and the forward and reverse migrations are in the lock. R3 MUST always escalate at every level. Classification MUST be computed by rules (file types, migration directories, effect lists in the plan), and a change the classifier cannot classify MUST be treated as R3.

Rationale: traffic rollback does not reverse migrations or external side effects (LEVEL4-PLUS §6).

#### SF-OPS-002 Canary with automated analysis

*Components:* C-DEPLOY, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Every factory-originated release in a domain at L4 or above MUST deploy first to a canary slice with a concurrent control slice of the same size on the previous version, and MUST be judged by automated analysis comparing canary with control on declared metrics (at least error rate, latency p50/p99, saturation and one domain-specific correctness signal). The analysis MUST use a statistical test with fixed false-alarm rate or a sequential always-valid method so that continuous monitoring does not inflate false rollbacks [R32, R66], and MUST check sample-ratio mismatch [R70]. Outcomes are `pass`, `fail` or `inconclusive`; each step MUST have a minimum duration and minimum sample (proposal: 30 min and 10,000 requests or the domain's equivalent). Canary step sizes (proposal 1%, 10%, 50%, 100%) and bake time (proposal 1 h) MUST be declared per domain.

Rationale: [R64, R66, R67].

#### SF-OPS-003 Automatic rollback

*Components:* C-DEPLOY · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

On analysis `fail`, or on SLO breach within the post-deploy watch window (proposal 24 h), the deploy controller MUST roll back to the last known good release without human action, verify the rollback by the same health metrics, and record `rollback` with the trigger, the metric values and the time from deploy to verified rollback. If rollback fails, the controller MUST freeze deploys for the domain (SF-CTL-001 scoped) and open a severity-1 escalation.

#### SF-OPS-004 Rollback drills with seeded regressions

*Components:* C-DEPLOY, C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Before a domain is promoted to L4, at least 20 seeded regressions (proposal) of distinct kinds (latency, error rate, a functional break behind a flag, a resource leak) MUST be deployed through canary in a production-like environment, and all MUST be rolled back automatically. After promotion, each round MUST include seeded regressions (proposal: at least 3) in real canary releases. SPIs: detection rate (target: all detected), canary MTTR (time from deploy to verified rollback; proposal p95 ≤ 15 min), and the false-rollback rate on clean releases (proposal ≤ 5%, reported with interval).

#### SF-OPS-005 Freeze and provenance checks precede every rollout step

*Components:* C-DEPLOY, C-KILL · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/controlplane.py::ControlPlane; tests/test_provenance_control.py::test_freeze_merges_alone_leaves_deploys_open

Each rollout step MUST check the deploy freeze state and re-verify the artifact's signature and provenance (SF-SUP-003). A freeze engaged mid-rollout MUST stop further steps; whether it also rolls back MUST follow the action requested (`freeze_deploys` stops; `halt` stops and rolls back in-flight releases).

#### SF-OPS-006 Human approval for release at L3

*Components:* C-DEPLOY, C-PACKAGER · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_factory.py::test_l3_denied_release

At L3, every production release MUST require a recorded human approval, and a denied approval MUST stop the release with status `rejected` and a ledger record. The approval request MUST show the release notes of SF-REL-023 (when available), gate results and the reversibility class.

## 5. Error budgets and DORA metrics

#### SF-OPS-010 Factory share of the error budget

*Components:* C-DEPLOY, C-TELEMETRY, C-POLICY · *Nature:* artifact, module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* analysis

Each service in a domain at L4 or above MUST have an SLO and an error budget, and a declared share of that budget allocated to factory-originated changes (proposal: 50% of the quarterly budget). Budget consumption MUST be attributed to the change that caused it (by deploy correlation or incident linkage). When the factory share is spent, the domain MUST automatically demote to human approval for release (and merge, if the consumption traces to defects rather than operations), via the control plane, until the next budget window and a human review. When any single factory change consumes more than 20% of the quarterly budget, a priority action item MUST be opened [R65].

#### SF-OPS-011 DORA metrics by origin

*Components:* C-TELEMETRY, C-DEPLOY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The factory MUST report deployment frequency, lead time for changes, change failure rate and time to restore, separately for factory-originated and human-originated changes in the same services, per round, with intervals for rates. The L4 claim for release is non-inferiority of change failure rate and time to restore against the human baseline (proposal margin: factory rate upper bound ≤ 1.5 × human point estimate).

Rationale: AI adoption has been associated with reduced delivery stability [R68, R69]; the factory's stability claim must be measured, not assumed.

#### SF-OPS-012 Escape attribution with a latency window

*Components:* C-TELEMETRY, C-DEPLOY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

A merged change is an escape if a defect is later attributed to it by revert, hotfix or incident linkage. Attribution MUST be recorded as a `defect_linked` ledger event naming the change, the defect category and the detection time. Escape rates MUST be computed only for changes whose latency window (proposal 30 days) has closed, and the escape-latency distribution MUST be reported so that the window can be widened until it covers most detections (proposal: the 90th percentile).

## 6. Escalation and incidents

#### SF-OPS-020 Escalation queue with service levels

*Components:* C-ORCH, C-TELEMETRY · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Escalations (policy escalate, inconclusive canary, budget exhaustion, repeated gate failure, R3 changes, seal mismatches) MUST enter a queue with an owner on call, a priority, and service levels (proposal: severity-1 acknowledged within 15 minutes at all times; others acknowledged for 95% of items within 4 business hours and resolved within 2 business days). Each item MUST record `escalation_opened`, acknowledgement, the human action taken and `escalation_resolved`. An item that breaches its SLA MUST be re-routed to a secondary and, for merge escalations, default to reject (fail closed). The share meeting SLA MUST be an SPI (≥ 95%, proposal).

#### SF-OPS-021 Escalations must be actionable

*Components:* C-ORCH · *Nature:* service · *Level:* L4 · *Phase:* P3 · *Verify:* inspection

Each escalation MUST carry: the reason codes, the risk vector and failing dimensions, the gate and review outcomes, the diff or artifact link, the reversibility class, what the factory would do by default, and the options available (approve, reject, edit spec, re-plan). A sample of resolved escalations (proposal 20 per round) MUST be inspected for "rubber-stamping" (acknowledgement without evidence of review, decision time below a floor), which is a defeater on goal G3 of the assurance case.

#### SF-OPS-022 Autonomous incident response at L5

*Components:* C-DEPLOY, C-KILL, C-TELEMETRY · *Nature:* artifact, module, policy · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

At L5, the factory MUST detect, contain (rollback or flag-off), mitigate and report incidents caused by its releases without human action, within declared SLOs (proposal: detection ≤ 10 min, containment ≤ 15 min from detection). Each round MUST inject at least three incidents of distinct kinds (proposal), each handled end to end and reported. Any incident involving R3 effects, data loss, or a security event MUST page humans regardless of level.

#### SF-OPS-023 Post-incident learning without self-grading

*Components:* C-TELEMETRY, C-EVOLVE · *Nature:* artifact, module · *Level:* L5 · *Phase:* P5 · *Verify:* inspection

Every incident and escape MUST produce a disagreement-register entry with a root-cause cluster and a resulting change: a new seeded case, a policy fix, a test, or an accepted residual risk. Proposals produced from incidents by the evolution engine MUST pass the governed loop (SF-EVO-001); the incident review itself MUST be signed by a human at least quarterly (proposal) at L5.

## 7. Failure modes and handling

| Failure | Detection | Handling | Requirement |
|---|---|---|---|
| Integrated tree differs from verified tree | Digest comparison | Refuse merge; re-queue | SF-REL-002 |
| Conflict resolution touches locked files | Path check | Reject candidate | SF-REL-003 |
| Unrecorded commit on protected branch | Weekly audit | Incident; freeze merges for domain | SF-REL-001 |
| Non-deterministic gate | Re-run disagreement | Exclude gate from auto-merge; fix | SF-REL-011 |
| Flaky locked test | Pass and fail on same tree | Escalate | SF-REL-012 |
| Doc drift | Generator `--check` | CI fails | SF-REL-022 |
| Canary inconclusive | Analysis outcome | L4: escalate; L5: extend once, then roll back | SF-OPS-002 |
| Rollback fails | Health check after rollback | Freeze deploys; severity-1 escalation | SF-OPS-003 |
| Unclassifiable change | Classifier returns none | Treat as R3; escalate | SF-OPS-001 |
| Factory error-budget share spent | Budget accounting | Automatic demotion | SF-OPS-010 |
| Escalation SLA breach | Queue timer | Re-route; merge default reject | SF-OPS-020 |

## 8. Open issues

1. Canary analysis needs traffic; low-traffic services may never reach the minimum sample, so their domains may be capped at L3 for release.
2. Attribution of budget consumption to a single change is ambiguous when changes interact.
3. R2 reversibility at L5 relies on tested reverse migrations on production-like copies; how representative such copies are is unmeasured.
4. Escape latency: short windows flatter the factory; long windows delay every promotion (LEVEL4-PLUS §13 item 8).
