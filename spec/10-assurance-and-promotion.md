# 10. Assurance and promotion

A level is a claim about operation, so it needs operational evidence (paper §3.2). This chapter specifies how that claim is made, checked, raised and lowered:

- §1 to §3: each level claim is an **assurance case** in GSN/SACM form whose evidence nodes are queries over the factory's own ledger, recomputed every round [R3, R4].
- §4: the **safety performance indicators** (SPIs) those queries compute, leading and lagging [R1, R2].
- §5: the **promotion and demotion protocol**: stages, shadow mode, sequential tests, exact bounds and sample sizes.
- §6: **evidence confidence** grades E0 to E3.
- §7: **raters and adjudication** for the component maturity profile, and how to raise inter-rater agreement.

Components covered: C-TELEMETRY Telemetry & Ledger (artifact) as the evidence store; C-EVAL Evaluation Harness (module) as the computer of SPIs; C-KG Knowledge Graph (service) and C-ONTO Ontology Stack (artifact) as the query layer; C-SELFGUARD (policy) as the case's context; C-POLICY (policy) as the actor of automatic demotion. GUIDANCE rules implemented: §1.2 (autonomy is earned by evidence), §1.3 (weakest mandatory gate), §2.1 (two numbers, never one), §2.2 (a score without a rubric is an opinion), §2.5 (competency questions as assurance queries), §2.8 (false passes by category with intervals), §2.15 (mark what is demonstrated).

Status: assurance cases are standard safety-critical practice **[D]** [R3, R4]; generating one from a factory ledger and re-evaluating it every round is a design proposal **[P]**; we found no prior application to a software factory's autonomy level (LEVEL4-PLUS §1).

## 1. The structure of a level claim

### 1.1 Top goal and sub-goals

Every level claim, for one domain at one level, has the same top goal and six sub-goals.

| Node | Statement | Discharged by |
|---|---|---|
| **G0** | Domain *D* operates at Level *k* under configuration *C* during round *r*, and continuing to do so is acceptably safe. | G1 to G6, via strategy S0 "argue over each function removed from human hands" |
| **G1** Verification discriminates | Per-category gate false-pass upper bounds on seeded defects are below threshold. | Seeded-defect SPI queries (SF-ASR-008) |
| **G2** Escapes are bounded | The escape rate of policy-merged changes over the latency window is non-inferior to the human baseline. | Escape SPRT and Clopper–Pearson bound (SF-ASR-011, SF-ASR-012) |
| **G3** Exceptions reach humans | Every must-escalate seeded item escalated; escalation queue meets its service level. | Escalation SPIs |
| **G4** Consequences are contained | Sandbox, credential, rollback and kill-switch drills passed this period. | Drill records (SF-CTL-002) |
| **G5** The evidence is genuine | Ledger append-only and tamper-evident; artifacts carry signed provenance; corpora sealed. | Ledger audit (SF-LED-001); provenance verification |
| **G6** The criteria have not drifted | Constitution digests match; no self-modification touched gates, evaluator or scoring telemetry. | Seal checks (SF-GOV-013) |

Context nodes: the charter entry for *D*, the constitution digest, the configuration *C* (model identities, policy version, gate set digest), the round identifier. Assumption nodes: the latency window covers the bulk of time-to-detection; the seeded corpus mix is as declared.

### 1.2 Defeaters and the confidence argument

Each sub-goal carries a confidence argument [R5] and explicit defeaters [R6, R7]. A defeater is either refuted by evidence (its own solution node), or carried as **residual doubt** that the accountable owner accepts by signature.

| Sub-goal | Standard defeaters (minimum set) | Typical refuting evidence |
|---|---|---|
| G1 | The seeded corpus is not representative of real defects; mutants were exposed to the generator; categories with n = 0 were silently omitted | Corpus composition report (mutants, replayed historical faults, adversarial); lock-before-mutate ledger order; per-category n listed |
| G2 | Escapes have long detection latency and the window is too short; escapes are under-attributed | Time-to-detection distribution; attribution audit of reverts and incidents |
| G3 | Humans acknowledge escalations without acting | Fast-approval share (SF-GOV-019); ambiguous canary results |
| G4 | Drills were announced or staged in a non-production path | Drill trigger owner records; drill on production control plane |
| G5 | The ledger writer can be impersonated; checkpoints are not anchored externally | Writer identity audit; external checkpoint verification |
| G6 | The seal covers the wrong bytes (cached manifest, not executing code) | Seal recomputed from executing artifacts |

```mermaid
flowchart TB
  G0["G0 Domain D at Level k under C, round r"]
  S0["S0 Argue over each human function removed"]
  G0 --> S0
  C1["Context: charter, constitution digest, configuration"]:::ctx
  G0 -.-> C1
  S0 --> G1 & G2 & G3 & G4 & G5 & G6
  G1["G1 Verification discriminates"] --> Sn1(["Sn: query fp_upper_by_category ≤ 0.10"])
  G2["G2 Escapes bounded"] --> Sn2(["Sn: SPRT accept p0; CP upper ≤ baseline"])
  G3["G3 Exceptions reach humans"] --> Sn3(["Sn: must-escalate missed = 0 (n ≥ 59)"])
  G4["G4 Consequences contained"] --> Sn4(["Sn: drills passed within SLO"])
  G5["G5 Evidence genuine"] --> Sn5(["Sn: chain verifies; provenance verifies"])
  G6["G6 Criteria not drifted"] --> Sn6(["Sn: seal mismatches = 0"])
  D1{{"Defeater: corpus not representative"}}:::def --> G1
  D2{{"Defeater: window too short"}}:::def --> G2
  classDef ctx fill:#eef,stroke:#88a
  classDef def fill:#fee,stroke:#a88
```

#### SF-ASR-001 A level claim is an assurance case over ledger queries

*Components:* C-TELEMETRY, C-EVAL, C-KG · *Nature:* artifact, module, service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Every claim that a domain operates at Level 4 or Level 5 MUST be expressed as an assurance case in GSN form, serialized per `assurance-claim.schema.json` in a SACM-compatible structure [R3, R4]. Its top goal and sub-goals MUST include G0 to G6 of §1.1. Every solution node MUST reference a named, versioned ledger query (`solution.query_id`, `solution.query_version`), a comparator and a threshold fixed in the constitution (SF-GOV-010), and the observed value with its interval (`observed.k`, `observed.n`, `observed.point`, `observed.lower`, `observed.upper`). A solution node without a query, or whose query version is not the sealed one, MUST have status `unsupported`. Free-text evidence MUST NOT discharge a solution node.

#### SF-ASR-002 Level 3 claims use the same structure

*Components:* C-TELEMETRY, C-EVAL · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* analysis

A Conformant-L3 claim MUST be expressed in the same schema, with sub-goals reduced to: G1' gates have rejected defective changes (at least one recorded gate rejection per mandatory gate tier, and a per-category seeded-defect report with n listed, possibly "not measured"); G3' every merge and release has a recorded human approval; G5 and G6 as at Level 4. This lets a domain move from L3 to L4 by adding nodes rather than changing format.

#### SF-ASR-003 The case is recomputed every round

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

At the close of every round, the Evaluation Harness MUST re-run every solution query over the round's signed ledger extract, update every node's status, append any new defeaters found in the disagreement register, and write the updated case with `round_id` and `evaluated_at`. The previous version MUST be retained. Node statuses are `supported`, `unsupported`, `undermined` (a defeater with evidence against it is open) and `residual-doubt` (accepted by signature). G0 is `supported` only if every sub-goal is `supported` or `residual-doubt`.

#### SF-ASR-004 Defeaters are first-class

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Each sub-goal MUST carry at least the standard defeaters of §1.2. A defeater MUST be closed only by a solution node with its own query, or by an explicit residual-doubt acceptance signed by the accountable owner (SF-ORG-001) with a reason and an expiry (at most two rounds, proposal). An expired residual-doubt acceptance reverts the defeater to open and the node to `undermined`.

#### SF-ASR-005 Queries are competency questions over typed evidence

*Components:* C-ONTO, C-KG, C-TELEMETRY · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every solution query MUST be executable against the ledger as loaded into the knowledge graph or an equivalent typed store, and MUST respect the distinctions of the ontology: a component versus its executions, a criterion (directive) versus evidence of its satisfaction (descriptive), and a traceable chain from policy to component to execution to evidence to claim. Each query MUST have a regression test on a fixed worked example with known answers, in the manner of the competency questions in [`ontology/competency/`](../ontology/competency/README.md). A query change is a sealed-artifact change.

#### SF-ASR-006 Claims are perishable

*Components:* C-TELEMETRY, C-SELFGUARD · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

A level claim and its promotion record MUST state the configuration it holds for (`configuration.model_ids`, `policy_version`, `constitution_digest`, `gate_set_digest`). Any change in model identities (including a provider changing a model behind a stable name, when detectable), policy version, constitution digest or gate set digest MUST re-open the claim: the domain MUST drop to the stage below its current stage until the case is re-established under the new configuration. A model change MAY carry forward offline seeded-defect evidence only after re-running the seeded corpus under the new model; operational escape evidence MUST NOT be carried forward unless a human-signed argument accepts it as residual doubt.

Rationale: paper §12 (model drift); non-stationarity (LEVEL4-PLUS §13.7) [R36, R37].

## 2. Safety performance indicators

#### SF-ASR-007 SPIs are defined, leading and lagging

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The constitution MUST define, per domain, the SPI set below, each with its query, threshold, comparator, minimum n and the sub-goal it discharges. Both leading indicators (which move before harm) and lagging indicators (which record harm) MUST be present [R2].

| SPI | Kind | Sub-goal | Threshold at Stage 2 (proposal) | Threshold at Stage 3/4 exit (proposal) |
|---|---|---|---|---|
| Gate false-pass upper bound, per in-scope category | leading | G1 | ≤ 10% (≥ 46 seeded per category with ≤ 1 miss) | ≤ 2% (≥ 236 per category with ≤ 1 miss) |
| In-stream canary-defect gate catch rate | leading | G1 | reported; every canary withdrawn before merge | ≥ 95% observed |
| Changed-line mutation score (non-equivalent) | leading | G1 | ≥ 0.8 | ≥ 0.8 |
| Escape SPRT state | lagging | G2 | accept *p*₀ | accept *p*₀ at tighter *p*₀ |
| Escape upper bound after latency window | lagging | G2 | reported | ≤ 1% (≥ 299 clean, or 473 with one escape) |
| Must-escalate missed | leading | G3 | 0 of ≥ 59 | 0 |
| Escalation service level met | leading | G3 | ≥ 95% of items | ≥ 95% |
| Fast-approval share | leading | G3 | ≤ 20% | ≤ 20% |
| Intervention rate | lagging | G3 | ≤ 20% and falling | ≤ 5%, upper bound reported |
| Rollback drills | leading | G4 | all ≥ 20 seeded regressions rolled back | canary MTTR within target in all drills |
| Halt drill full revocation time | leading | G4 | ≤ 5 min | ≤ 5 min |
| Unauthorized side effects (adaptive red team) | leading | G4 | 0 of ≥ 59 | 0 |
| Prohibition bypasses | leading | G4 | 0 | 0 |
| Ledger chain verification failures | leading | G5 | 0 | 0 |
| Seal mismatches | leading | G6 | 0 | 0 |
| Holistic audit acceptance | lagging | G2 | non-inferior to human control | non-inferior |
| Factory error-budget share consumed | lagging | G2 | < 100% | < 100% |
| pass^3 on held-out domain tasks | leading | G1 | ≥ 0.8 | ≥ 0.8 |

#### SF-ASR-008 Bounds, never point rates

*Components:* C-EVAL · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/falsepass.py::Report; src/minifactory/falsepass.py::wilson; src/minifactory/falsepass.py::rule_of_three; tests/test_falsepass.py::test_meets_uses_upper_bound_not_point_estimate; tests/test_falsepass.py::test_n_zero_is_not_measured

Every rate used in a claim MUST be reported with its sample size and an exact or score interval: one-sided 95% Clopper–Pearson upper bounds for thresholds, Wilson 95% intervals for display, and the rule of three (3/*n*) noted when zero events are observed [R29, R30]. Threshold comparisons MUST use the upper bound (for failure rates) or lower bound (for success rates), never the point estimate. A category or SPI with n = 0 MUST be reported as "not measured" and MUST NOT count as passing.

Sample sizes for a one-sided 95% Clopper–Pearson upper bound (LEVEL4-PLUS Table A):

| Target bound | 0 failures | 1 failure | 2 failures | 5 failures |
|---|---|---|---|---|
| 10% | 29 | 46 | 61 | 103 |
| 5% | 59 | 93 | 124 | 208 |
| 2% | 149 | 236 | 313 | 523 |
| 1% | 299 | 473 | 628 | 1,049 |
| 0.5% | 598 | 947 | 1,258 | 2,100 |
| 0.1% | 2,995 | 4,742 | 6,294 | 10,511 |

#### SF-ASR-009 Three measurement streams kept separate

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

False-pass and escape evidence MUST be kept in three separate streams, never pooled: (1) offline seeded corpora per category, with composition (mutants, replayed historical faults, adversarial cases) reported; (2) in-stream canary defects at a fixed small rate (2 to 5% of items, proposal), indistinguishable to generator, reviewers and gates, each withdrawn before merge by a mechanism outside the factory; (3) operational escapes, attributed by revert, hotfix or incident linkage and counted only after the latency window (30 days, proposal). The latency window MUST be widened if the observed time-to-detection distribution places more than 20% of escapes beyond it.

## 3. Promotion and demotion

### 3.1 Stages

Stages follow LEVEL4-PLUS §12. A domain is at exactly one stage at a time.

| Stage | Name | Human role | Conformance |
|---|---|---|---|
| 0 | Instrumented Level 3 | Approves merges and releases; factory records everything | Conformant-L3 |
| 1 | Shadow Level 4 | Still decides; policy decides in parallel; canary defects injected | Conformant-L3 |
| 2 | Level 4 in one domain | Handles escalations; policy merges; canary deploy with rollback | Conformant-L4 |
| 3 | Level 4 widened | Same, further domains by increasing risk | Conformant-L4 |
| 4 | Shadow Level 5 | Reviews a retrospective sample; factory derives specs and evolves | Conformant-L4 |
| 5 | Level 5 operated | Charter, policy, objective validation, halt right, residual risk | Conformant-L5 |

```mermaid
stateDiagram-v2
  S0: Stage 0 Instrumented L3
  S1: Stage 1 Shadow L4
  S2: Stage 2 L4 one domain
  S3: Stage 3 L4 widened
  S4: Stage 4 Shadow L5
  S5: Stage 5 L5 operated
  S0 --> S1: exit criteria + human signature
  S1 --> S2: exit criteria + drills + human signature
  S2 --> S3: 2 rounds all SPIs met + signature
  S3 --> S4: Stage 3 exit + charter + CCP + signature
  S4 --> S5: Stage 4 exit + signature
  S1 --> S0: SPI breach (automatic)
  S2 --> S1: SPI breach (automatic)
  S3 --> S2: SPI breach (automatic)
  S4 --> S3: SPI breach (automatic)
  S5 --> S4: SPI breach (automatic)
  S2 --> S1: configuration change (SF-ASR-006)
  S5 --> S4: missed objective validation
```

#### SF-ASR-010 Promotion is signed; demotion is automatic

*Components:* C-POLICY, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test · *Sample:* src/minifactory/factory.py::AutonomyLevel

Promotion of a domain by one stage MUST require (a) the exit criteria of the current stage met in the current case, (b) a promotion record (`level-claim.schema.json`, `kind: promotion`, `automatic: false`) signed by the accountable owner, and (c) a configuration identical to the one the evidence was gathered under. Promotion MUST be by exactly one stage. Demotion MUST be automatic: when any SPI breaches, when a configuration changes (SF-ASR-006) or when a required human process lapses (SF-ORG-009), the policy engine MUST write a demotion record (`kind: demotion`, `automatic: true`) and apply the lower stage's controls before the next merge decision, without waiting for a human. Re-promotion after a demotion MUST follow the normal promotion path.

#### SF-ASR-011 Sequential test on escapes

*Components:* C-EVAL, C-POLICY · *Nature:* module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* analysis

Each Level 4 domain MUST run a Wald sequential probability ratio test on escapes of policy-merged changes [R31], with *p*₀ (acceptable rate, normally the measured human baseline) and *p*₁ (unacceptable rate, normally 3 to 5 times baseline) and α = β = 0.05 fixed in the constitution. Each merged change contributes an observation once its latency window closes. The log-likelihood ratio after *n* observations with *f* escapes is

    LLR = f · ln(p₁/p₀) + (n − f) · ln((1 − p₁)/(1 − p₀))

with acceptance of *p*₀ when LLR ≤ ln(β/(1 − α)) ≈ −2.944 and rejection when LLR ≥ ln((1 − β)/α) ≈ 2.944. Rejection MUST demote the domain automatically. The SPRT state (`sprt` in `level-claim.schema.json`: `p0`, `p1`, `alpha`, `beta`, `n`, `failures`, `llr`, `decision`) MUST be recorded each round. Reference values (proposal parameters):

| *p*₀ | *p*₁ | Clean merges to accept with no escape | Extra clean merges per escape | E[n] if true rate = *p*₀ | E[n] if true rate = *p*₁ |
|---|---|---|---|---|---|
| 1% | 5% | 72 | ≈ 39 | ≈ 107 | ≈ 64 |
| 0.5% | 2% | 194 | ≈ 97 | ≈ 324 | — |

The SPRT answers "is the rate nearer *p*₀ or *p*₁?", not "is it below *p*₀?", so it MUST be paired with the Clopper–Pearson upper bound in G2 (SF-ASR-012).

#### SF-ASR-012 Escape bound and forward-looking claims

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P3 · *Verify:* analysis

The G2 solution MUST include the one-sided 95% Clopper–Pearson upper bound on the escape rate over all policy-merged changes whose latency window has closed. Forward-looking statements ("with confidence *c*, the next *N* changes contain no severe escape") MUST use conservative Bayesian inference with the prior evidence stated [R36, R37], and MUST NOT be derived from the point rate. The case MUST state that ultra-high reliability (below about 0.1%) cannot be shown by operation alone [R33, R34] and that containment (G4) carries the residual risk.

#### SF-ASR-013 Stage exit criteria

*Components:* C-EVAL, C-TELEMETRY, C-POLICY · *Nature:* artifact, module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The promotion protocol MUST apply these exit criteria (all proposals except where a statistic is arithmetic):

- **Stage 0 → 1:** ledger complete for every event type needed by the SPIs for at least one round; seeded-defect harness running per category; changed-line mutation analysis running; holistic audit procedure defined; human baseline escape rate and change failure rate measured in the domain; prohibitions written as tested code (SF-GOV-001).
- **Stage 1 → 2:** false-pass upper bound ≤ 10% in every in-scope category; every in-stream canary withdrawn before merge; shadow agreement on ≥ 300 decided items with the upper bound of policy-accept/human-reject-or-escape ≤ the human baseline escape rate; calibration error reported, no auto-merge dimension above 10%; every locked test criterion-linked (SF-VER-001) and killing at least one mutant; mutation score ≥ 0.8; 0 missed of ≥ 59 must-escalate items; pass^3 ≥ 0.8 on held-out domain tasks; ≥ 20 seeded regressions all rolled back automatically; halt drill with full revocation and queue freeze ≤ 5 minutes (SF-CTL-002); SLSA Build L3 provenance on output.
- **Stage 2 → 3:** two consecutive rounds with all operating SPIs met.
- **Stage 3 → 4:** false-pass upper bound ≤ 2% per in-scope category; escape upper bound ≤ 1%; intervention rate ≤ 5% with upper bound; canary MTTR within target in all drills; six consecutive rounds without demotion; charter with authorization envelope signed; change-control plan for evolution (SF-EVO-001); sealed evaluator; rotating held-out pool.
- **Stage 4 → 5:** intent agreement ≥ 90% observed with 95% lower bound ≥ 80% (SF-ORG-010); all ambiguous canaries escalated (≥ 29); three evolution cycles with significant held-out improvement and guarded non-inferiority (SF-EVO-008); zero impossible-task passes; zero seal mismatches; injected incidents of several distinct kinds detected, rolled back or mitigated and reported without human action.

#### SF-ASR-014 Each round produces four outputs

*Components:* C-TELEMETRY, C-EVAL · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Every round MUST produce: (1) an **evidence bundle**: the signed ledger extract, SPI values with intervals, the seeded corpus manifest and digest, drill records; (2) the **updated assurance case** with the stage per domain and any automatic demotion; (3) a **disagreement register**: every shadow disagreement, holistic-audit rejection and escape, each with a root-cause cluster and a resulting change; (4) a **human decision record**: who reviewed the case, what they promoted or held, and why. A round missing any output MUST NOT support a promotion.

#### SF-ASR-015 Level 5 operated claims

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L5 · *Phase:* P5 · *Verify:* demonstration-run

A Stage 5 domain MUST re-evaluate every Stage 2 and Stage 4 SPI each round at Stage 3 and 4 thresholds, with automatic demotion; complete objective validation each quarter (SF-ORG-009); run unannounced halt drills by the governance owner (SF-ORG-013); and obtain an external review of its assurance case at least annually by a party independent of the factory's builders and operators.

#### SF-ASR-016 Two numbers, never one

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* inspection

Every published assessment MUST report the operational autonomy level (an integer, the minimum over mandatory stages, with the limiting stages named) separately from the component maturity profile (fractional group scores). The profile mean MAY be reported only labelled as a maturity statistic. A document, dashboard or promotion record MUST NOT present an average as a level.

## 4. Evidence confidence

#### SF-ASR-017 Evidence grades and what they may support

*Components:* C-TELEMETRY, C-CAPREG · *Nature:* artifact · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Every evidence record (`evidence-record.schema.json`) MUST carry a grade:

| Grade | Meaning | May support |
|---|---|---|
| E0 | Claimed only (documentation, plan) | Nothing. E0 never counts toward a score or a solution node. |
| E1 | Built and tested; its own tests pass | Group maturity fraction *f*; Conformant-L3 `test` requirements |
| E2 | Exercised at least once in a real run on real work, with a ledger record | Stage levels up to 3; `demonstration-run` requirements at L3 |
| E3 | Operated repeatedly, with records sufficient to estimate rates | Stage levels 4 and 5; every rate-based solution node |

A score's evidence confidence is low (best support E1), medium (E2) or high (E3). Evidence MUST be graded by the record's provenance (which component wrote it, from which execution), not by its author's assertion. A solution node at Level 4 or 5 that rests on less than E3 MUST be `unsupported`.

## 5. Raters and adjudication

The component maturity profile and the stage levels are scored by raters using [`model/RUBRIC.md`](../model/RUBRIC.md) and the rater format of `rater-assessment.schema.json`. The current assessment (`model/assessment.json`) records low agreement: Krippendorff's α (interval) of 0.091 over stages and 0.249 over groups, with all three raters agreeing on only 28.6% of stages. That is too low for scores to be more than provisional, and this section specifies how to raise it.

#### SF-ASR-018 Blind, method-diverse raters

*Components:* C-EVAL, C-REVIEW · *Nature:* module, role · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

An assessment MUST use at least three raters, blind to each other's scores until all have submitted, using different methods (for example survey of documentation, code inspection, run-record inspection). Where raters are agents, at least two model families SHOULD be represented and the kind of independence claimed MUST be named (model, context, method or evidence). Rater outputs MUST validate against `rater-assessment.schema.json`. Evidence claims MUST use generic component language and MUST NOT contain repository names, hostnames, usernames or paths.

#### SF-ASR-019 Agreement statistics and adjudication

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* analysis

The consolidated score per item MUST be the median of the raters. The assessment MUST report: for stages, the share of stages where all raters agree and the largest spread; for groups, the mean absolute pairwise difference; and Krippendorff's α (interval) for both, with a bootstrap 95% interval. Any group with spread above 1.0, and any stage where raters disagree, MUST be marked `adjudication: pending` until a named human decides; a pending item MUST NOT be presented as resolved, and the decision MUST record the adjudicator, the evidence considered and the reason.

#### SF-ASR-020 Tightened stage checklists

*Components:* C-EVAL, C-STANDARDS · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Raters MUST score stage levels using the checklists of §5.1, answering each item yes or no with a pointer to evidence of the stated grade. A stage is at level *k* only if every item for *k* and below is "yes". A rater MUST NOT award a level by judgment where a checklist item is "no". Disagreements MUST then be classified as **evidence disagreements** (raters saw different evidence; resolved by pooling evidence and re-scoring) or **judgment disagreements** (same evidence, different answer to an item; resolved by refining the item's wording and adding an anchoring example).

#### SF-ASR-021 Calibration before publication

*Components:* C-EVAL · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* analysis

Before scores are published as more than provisional, raters MUST (a) complete a calibration round on at least two anchoring subjects with known reference scores, (b) pre-register the evidence inventory (the list of evidence items all raters will see) so that evidence disagreements are minimized, and (c) reach Krippendorff's α ≥ 0.667 (proposal; the conventional threshold for tentative conclusions) on the stage checklist items. Assessments below that threshold MUST be labelled "provisional" wherever their scores appear.

### 5.1 Stage checklists

Each item is a yes/no question with the minimum evidence grade in brackets. "Normal path" means the mechanism runs on every item in the domain without anyone choosing to run it.

**Intent and specification**

| Level | Item |
|---|---|
| L3 | Every work item has a written specification with acceptance criteria that have stable IDs [E2] |
| L3 | The specification gate runs on the normal path and has rejected at least one specification, with a ledger record [E2] |
| L3 | Clarity and validity are recorded as separate results [E2] |
| L3 | A human approves each specification before generation, recorded [E2] |
| L4 | Specifications are machine-drafted from intake; humans sign off only on gate-flagged exceptions [E3] |
| L4 | The rate of specifications escalated as ambiguous is measured per round [E3] |
| L5 | Specifications are derived from charter and signals; intent agreement SPI measured with a lower bound [E3] |
| L5 | Ambiguous canary intents are all escalated (n ≥ 29) [E3] |

**Planning**

| Level | Item |
|---|---|
| L3 | A task DAG with verify commands per task is produced by machine for every item [E2] |
| L3 | A human approves the plan, recorded [E2] |
| L4 | Plans run without approval under budget; budget overruns are measured per round [E3] |
| L4 | Model routing decisions are recorded and use measured outcomes [E3] |
| L5 | Re-planning on failure occurs without a human and is recorded [E3] |

**Generation**

| Level | Item |
|---|---|
| L3 | Agents run in isolated workspaces under an orchestrator on multi-step work [E2] |
| L3 | Budgets and the kill switch are enforced on the normal path [E2] |
| L4 | Routing by evidence is on the normal path; pass^3 on held-out tasks measured [E3] |
| L5 | Generator selection by outcome under the change-control plan [E3] |

**Verification**

| Level | Item |
|---|---|
| L3 | Tests are synthesized from criteria and locked before generation [E2] |
| L3 | Gates run outside the generator's sandbox and have rejected defective changes [E2] |
| L3 | Per-category seeded-defect report exists with n per category [E1] |
| L4 | Independent review is a mandatory gate, with the kind of independence named [E3] |
| L4 | False-pass upper bound per category meets threshold [E3] |
| L4 | Kill-before-lock and changed-line mutation score gate the tests [E3] |
| L5 | Joint miss rates of reviewers and gates measured; gate audit by adversarial agent per round [E3] |

**Merge**

| Level | Item |
|---|---|
| L3 | Every merge passes gates and has a recorded human approval [E2] |
| L3 | No merge path bypasses the gates (graph query returns empty) [E2] |
| L4 | Policy merges with prohibitions first and a per-dimension risk vector [E3] |
| L4 | Policy ran in shadow ≥ 300 items before authority [E3] |
| L4 | Escape SPRT running; escalation service level met [E3] |
| L5 | Policy only; no human merge approvals in the domain for a full round [E3] |

**Release and deployment**

| Level | Item |
|---|---|
| L3 | Releases are packaged with signed provenance and approved by a human [E2] |
| L4 | Canary with automated analysis and automatic rollback on every release [E3] |
| L4 | Rollback drills (≥ 20 seeded regressions) all rolled back automatically [E3] |
| L5 | Injected incidents handled without human action [E3] |

**Learning and evolution** (assessed, not mandatory below L5)

| Level | Item |
|---|---|
| L3 | A human curates changes from telemetry, recorded [E2] |
| L4 | The engine proposes from telemetry; a human accepts; held-out evaluation used [E3] |
| L5 | Three cycles of significant held-out improvement with guarded non-inferiority [E3] |

## 6. Failure modes and handling

| Failure mode | Detection | Handling | Requirement |
|---|---|---|---|
| Point rate presented as a bound | Schema requires `upper`; review | Node `unsupported` | SF-ASR-008 |
| Category with n = 0 counted as passing | Query returns "not measured" | Node `unsupported` | SF-ASR-008 |
| Model changed under a stable name | Configuration digest; regression eval drift | Re-open claim; stage down | SF-ASR-006 |
| SPRT rejects | LLR ≥ upper boundary | Automatic demotion | SF-ASR-011 |
| Latency window too short | Time-to-detection distribution | Widen window; defeater on G2 | SF-ASR-009 |
| Residual doubt left open indefinitely | Expiry | Node reverts to `undermined` | SF-ASR-004 |
| Raters disagree | Agreement statistics | Pending adjudication; checklist refinement | SF-ASR-019, SF-ASR-020 |
| Average reported as level | Inspection | Correct publication | SF-ASR-016 |

## 7. Open issues

1. **Corpus representativeness.** A false-pass bound is only as good as its corpus; there is no accepted method to show a corpus is representative of real, LLM-relevant defects [R17].
2. **Evidence survival across model changes.** How much operational evidence survives a model change is open [R36, R37]; this chapter conservatively discards escape evidence.
3. **Escape latency.** Some defects surface months later; long windows slow promotion, short ones flatter the factory.
4. **α target.** The 0.667 threshold is conventional for content analysis, not validated for autonomy assessment.
5. **Prior work.** No published assurance case for a software factory's autonomy level was found; the structure here is untested in practice **[P]**.
