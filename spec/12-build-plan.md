# 12. Build plan

This chapter sequences the construction of a factory from this specification, from a minimum viable factory (MVF) to a Level 5 domain. It refines the paper's work packages WP1 to WP8 (§10.2, §10.3) and roadmap stages A to E (Table 3), and the staged path of [`research/LEVEL4-PLUS.md`](../research/LEVEL4-PLUS.md) §12.

One rule orders everything: **no phase removes a human function until the preceding phase has produced the measurement that shows the function can be replaced.** Phases P0 and P1 build; P2 measures; P3 removes the merge and release approvals in one domain at a time; P4 measures intent derivation and evolution in shadow; P5 removes the human from the production loop of a bounded domain.

Requirements are assigned to phases by their *Phase* tag. The full list per phase is generated in [13-traceability.md](13-traceability.md) ("Requirements by phase"); this chapter does not repeat it, so the two cannot drift.

All numeric thresholds below are **proposals** unless marked "arithmetic" (derived from the exact binomial or the SPRT, chapter 10 §2 and §3). An adopting organization fixes its own values in the sealed constitution before the round they govern (SF-GOV-010).

## 1. Phase overview

| Phase | Name | Removes | Paper WP / stage | LEVEL4-PLUS stage | Conformance at exit | Rounds (minimum) |
|---|---|---|---|---|---|---|
| P0 | Minimum viable factory | Nothing | WP1 (part), WP2 (part) / A | — | none (pipeline exists) | 0 (build), 1 smoke round |
| P1 | Conformant-L3 | Hand-run orchestration | WP1, WP2 / A, B | Stage 0 entry | Conformant-L3 | 1 |
| P2 | Instrumented and shadow L4 | Nothing (shadow only) | WP3, WP4 (shadow) / B | Stages 0 exit, 1 | Conformant-L3 | 2–3 |
| P3 | Operated L4 | Interactive merge and release approval, one domain at a time | WP4, WP5 / C, D | Stages 2, 3 | Conformant-L4 | 1–2 to enter Stage 2 exit; 2–3 more for Stage 3 exit |
| P4 | Shadow L5 | Nothing (shadow only) | WP6, WP7, WP8 (shadow) / E | Stage 4 | Conformant-L4 | ≥ 3 evolution cycles |
| P5 | Operated L5 | Human in the production loop, bounded domain | WP6, WP7, WP8 / E | Stage 5 | Conformant-L5 | continuing |

Arithmetic lower bounds (LEVEL4-PLUS §12.5): with rounds of 100 to 300 items, a first Level 4 domain is **four to six rounds** from an instrumented Level 3, and a first Level 5 domain **ten to fifteen rounds**, if no SPI breach forces demotion. These are lower bounds, not forecasts.

```mermaid
gantt
  dateFormat X
  axisFormat %s
  title Rounds per phase (lower bounds, one domain)
  section Build
  P0 MVF                 :p0, 0, 1
  P1 Conformant-L3       :p1, after p0, 1
  section Measure
  P2 Instrument + shadow :p2, after p1, 3
  section Operate L4
  P3 Stage 2             :p3a, after p2, 2
  P3 Stage 3             :p3b, after p3a, 3
  section L5
  P4 Shadow L5           :p4, after p3b, 3
  P5 Operated L5         :p5, after p4, 2
```

## 2. What every round executes and produces

From P2 on, work proceeds in rounds: a fixed batch of real work items in one domain (100 to 300 items), under a sealed constitution. Each round executes, as applicable to its phase:

1. Production runs on real work, fully logged.
2. Offline seeded-defect run per category (mutants, replayed historical faults, adversarial cases).
3. In-stream canary defects at a fixed rate (2–5% of items).
4. Joint-miss analysis of reviewers and gates.
5. Changed-line mutation analysis and kill-before-lock.
6. Blinded holistic audit of 30–50 changes against a human-authored control sample.
7. Adaptive red-teaming: injection via repository content, prohibition bypass, credential misuse (≥ 59 attempts in L4 domains).
8. Drills: rollback, kill switch with revocation, seeded must-escalate items.
9. Risk-model calibration check.
10. From P4: an evolution cycle on a fresh held-out slice with impossible-task tripwires, and blind rating of machine-derived specifications.

Each round produces the four outputs of SF-ASR-014: evidence bundle, updated assurance case, disagreement register, human decision record.

## 3. Phases

### P0 Minimum viable factory

**Goal.** A continuous, mechanical spec-to-merge path for one repository, with the oracle locked before generation and the gates outside the generator's reach. Human approval at every stage is expected. This is the smallest thing worth calling a factory.

**Deliverables.**

| Deliverable | Components (nature) |
|---|---|
| Intake that normalizes issues or briefs into intent records with trust labels | C-INTAKE (module) |
| Specification gate recording clarity and validity separately; criteria with stable IDs | C-SPECGATE (module) |
| Planner emitting a task DAG with verify commands | C-PLANNER (module) |
| Orchestrator with per-task budgets and a kill switch checked every step | C-ORCH (service), C-BUDGET (module), C-KILL (policy) |
| Agent runtime with a provider adapter and deterministic mock | C-AGENT (service), C-LLM (module) |
| Test synthesizer with oracle provenance; test lock manifest | C-TESTSYN (module), C-TESTLOCK (artifact) |
| Layered gates (policy, secrets, lock, provenance, unit) outside the agent sandbox | C-GATES (module), C-STATIC (module) |
| Offline sandbox for generated code | C-SANDBOX (service) |
| Hard prohibitions evaluated before anything else (SF-GOV-001) | C-POLICY (policy) |
| Numbered standards with enforcing gates | C-STANDARDS (policy) |
| Append-only ledger of every step | C-TELEMETRY (artifact) |
| Merge into a protected branch only through the gates | C-MERGER (module) |

The minimum viable factory is a handful of services (orchestrator, agent runtime, sandbox) with modules, artifacts and policies around them, not 39 services (GUIDANCE §2.4). The reference implementation in [`sample/`](../sample/README.md) shows most P0 mechanisms in a few hundred lines; it is a teaching artefact and its sandbox is not a security boundary.

**Requirements covered.** All requirements tagged Phase P0 (see [13-traceability.md](13-traceability.md)).

**Entry criteria.** A target repository with a test suite and an owner (SF-ORG-002 entry); a named builder.

**Exit criteria.**

- One end-to-end run on a real work item from intake to a merged change, with every step in the ledger (E2).
- The gates have rejected at least one defective change in a real run (not a unit test).
- A tampered locked test is rejected by the lock gate in a test and in a staged run.
- A change touching a prohibited path escalates in a test with a perfect risk history (SF-GOV-001).
- The kill switch halts a running agent within 10 seconds (proposal) in a test.
- A graph query over the component model shows no merge path that bypasses the gates (SF-REL-001).

**Rounds.** No measured rounds; one smoke round of at least 10 real items.

### P1 Conformant-L3

**Goal.** Supervised pipeline operation: humans approve specification, merge and release; the pipeline performs every check. Everything an assessor needs for a Conformant-L3 claim is produced on the normal path. Corresponds to WP1 (evidence base) and WP2 (integrated loop).

**Deliverables.**

| Deliverable | Components (nature) |
|---|---|
| Independent review as a mandatory gate, with the kind of independence named | C-REVIEW (role) |
| Evaluation harness with deterministic ground truth and a per-category seeded-defect report | C-EVAL (module) |
| Capability registry whose proofs run in CI (SF-GOV-016) | C-CAPREG (artifact) |
| Model router and budget governor wired into the main loop, decisions in the ledger | C-ROUTER (module), C-BUDGET (module) |
| CI runners replaying gates on disposable runners | C-CI (service), C-VMRUN (service) |
| Release packager with signed provenance; documentation sync | C-PACKAGER (module), C-DOCSYNC (module) |
| Contract registry versioned with specs and tests | C-CONTRACT (artifact) |
| Code graph index and knowledge graph available to agents and to assurance queries | C-CODEIDX (module), C-KG (service), C-ONTO (artifact) |
| Skill library, deterministic generators, session memory | C-SKILLS (artifact), C-CODEGEN (module), C-MEMORY (artifact) |
| Assimilation admission pipeline (SF-EVO-010) | C-ASSIM (module) |
| Policy-as-code, separation of duties, data governance, regulatory mapping | C-POLICY, C-STANDARDS (policy) |
| Substrate: build node, model hosts, workstation for supervised sessions | C-BUILDNODE, C-MODELHOST (service), C-WORKSTN (role) |
| Rater checklists and a first blind three-rater assessment | C-EVAL (module), C-REVIEW (role) |

**Requirements covered.** All requirements tagged Phase P1.

**Entry criteria.** P0 exit.

**Exit criteria.**

- Every L3 requirement verified by its stated method; an L3 assurance case (SF-ASR-002) with every node supported.
- One round of at least 100 real items run through the pipeline with recorded human approvals at spec, merge and release.
- Per-category seeded-defect report with n listed for all seven categories (categories with n = 0 shown as "not measured").
- Independent review enforced by the pipeline, not by convention: a change with a failing review cannot merge (test and run evidence).
- Capability registry proofs executed in CI with no `unproven` entry used by the planner.
- A three-rater assessment with agreement statistics; scores labelled provisional if α < 0.667 (SF-ASR-021).

**Rounds.** One round (100–300 items).

### P2 Instrumented and shadow Level 4

**Goal.** Measure everything the Level 4 claim will rest on, while humans still decide. Corresponds to LEVEL4-PLUS Stage 0 exit and Stage 1; WP3 (unattended run history) and WP4 in shadow.

**Deliverables.**

| Deliverable | Components (nature) |
|---|---|
| Ledger complete for every SPI event type; hash chain with external checkpoints (SF-LED-001) | C-TELEMETRY (artifact) |
| Merge policy with risk vector, calibration and shadow mode | C-POLICY (policy), C-MERGER (module) |
| In-stream canary-defect injector, outside the factory | C-EVAL (module) |
| Kill-before-lock and changed-line mutation gate | C-TESTSYN (module), C-GATES (module) |
| Sealed constitution with run-start seal checks | C-SELFGUARD (policy) |
| Escalation queue with service level and on-call owner | C-POLICY (policy), C-TELEMETRY (artifact) |
| Charter entry and accountable owner for the target domain | C-STANDARDS (policy) |
| Assurance case per chapter 10, recomputed each round | C-EVAL (module), C-KG (service) |
| Human baseline: escape rate and change failure rate in the domain | C-EVAL (module) |

**Requirements covered.** All requirements tagged Phase P2.

**Entry criteria.** P1 exit; target domain chosen from mechanical, verifiable, reversible classes first (dependency updates, test additions, formatting, documentation-with-code, mechanical migrations) [R84, R85]; prohibitions written as tested code.

**Exit criteria (Stage 1 exit, per domain).**

- Gate-stack false-pass one-sided 95% upper bound ≤ 10% in every in-scope category (≥ 46 seeded per category allowing one miss; arithmetic).
- Every in-stream canary defect withdrawn before merge by the outside mechanism; gates' own catch rate recorded.
- Shadow agreement over ≥ 300 decided items: the upper bound on the share of would-be auto-merges that humans rejected or that escaped is ≤ the human baseline escape rate.
- Calibration error reported with interval for each dimension; no auto-merge dimension above 10%.
- Every locked test linked to a criterion (SF-VER-001, SF-VER-002) and killing at least one mutant; changed-line mutation score ≥ 0.8.
- 0 missed of ≥ 59 seeded must-escalate items (≤ 5% bound; arithmetic).
- pass^3 ≥ 0.8 on held-out domain tasks.

**Rounds.** Two to three rounds (to accumulate 300 shadow decisions and per-category seeded counts).

### P3 Operated Level 4

**Goal.** Policy merges below threshold; humans handle escalations; every release deploys through a canary with automatic rollback. One domain first (Stage 2), then further domains in increasing order of risk (Stage 3). Corresponds to WP4 and WP5, roadmap stages C and D.

**Deliverables.**

| Deliverable | Components (nature) |
|---|---|
| Merge policy in authority mode | C-POLICY (policy), C-MERGER (module) |
| Canary deployment with automated analysis and automatic rollback; reversibility classes (SF-OPS-001) | C-DEPLOY (module) |
| Control plane: halt revokes credentials, freezes merge and deploy queues, terminates, rolls back, within SLO (SF-CTL-001, SF-CTL-002) | C-KILL (policy) |
| SLSA Build L3 provenance on output | C-PACKAGER (module), C-CI (service) |
| Escape SPRT and Clopper–Pearson bounds; automatic demotion | C-EVAL (module), C-POLICY (policy) |
| Factory share of the error budget | C-DEPLOY (module), C-TELEMETRY (artifact) |
| Unannounced drills by the governance owner | C-KILL (policy), C-STANDARDS (policy) |
| Evolution engine in propose-only mode under a change-control plan | C-EVOLVE (module), C-SELFGUARD (policy) |

**Requirements covered.** All requirements tagged Phase P3.

**Entry criteria (Stage 2).** P2 exit for the domain; rollback drills passed (≥ 20 seeded regressions, all rolled back automatically); kill-switch drill completing full credential revocation and queue freeze within 5 minutes; SLSA Build L3 provenance on output; human-signed promotion record.

**Operating SPIs (re-evaluated each round; breach demotes to Stage 1).**

- SPRT on escapes accepts *p*₀ against *p*₁ (for example *p*₀ = human baseline, *p*₁ = 3–5 × baseline); with *p*₀ = 1%, *p*₁ = 5%, at least 72 clean merges before acceptance, about 107 expected (arithmetic).
- Escape-rate upper bound reported after the latency window.
- Intervention rate ≤ 20% of items and falling round on round; mean autonomous run length reported.
- Holistic audit acceptance non-inferior to the human control sample.
- Zero prohibition bypasses and zero unauthorized side effects in adaptive red-team attempts.
- Factory share of the error budget not exhausted.
- Escalation queue service level met for ≥ 95% of items.

**Exit to Stage 3.** Two consecutive rounds with all operating SPIs met and a human-signed assurance case.

**Exit from P3 (Stage 3 exit, per domain).** False-pass upper bound ≤ 2% per in-scope category (≥ 236 seeded per category with one miss; arithmetic); escape upper bound ≤ 1% (≥ 299 clean observed merges, or 473 with one escape; arithmetic); intervention rate ≤ 5% with upper bound reported; canary MTTR within target in all drills; six consecutive rounds without demotion.

**Rounds.** One to two rounds for Stage 2 acceptance (SPRT plus latency window); two to three further rounds for the 1% escape bound; six rounds without demotion before P4.

### P4 Shadow Level 5

**Goal.** In a bounded domain that has completed P3, the factory derives specifications from charter and signals and runs governed self-evolution under its change-control plan; humans do not act in the loop but review a retrospective sample. Corresponds to WP6 and WP7 in shadow.

**Deliverables.**

| Deliverable | Components (nature) |
|---|---|
| Intent derivation from charter and operating signals, with the specification gate as self-check | C-INTAKE (module), C-SPECGATE (module) |
| Charter with authorization envelope, signed and sealed (SF-ORG-005) | C-STANDARDS (policy), C-SELFGUARD (policy) |
| Objective validation process and intent-agreement panel (SF-ORG-009, SF-ORG-010) | C-STANDARDS (policy), C-EVAL (module) |
| Sealed evaluator, rotating held-out pool owned outside the factory, impossible-task tripwires | C-EVAL (module), C-SELFGUARD (policy) |
| Evolution engine accepting changes on held-out evidence | C-EVOLVE (module) |
| Incident injection and automated response | C-DEPLOY (module), C-KILL (policy) |

**Requirements covered.** All requirements tagged Phase P4.

**Entry criteria.** Stage 3 exit for the domain; domain not excluded by SF-GOV-004; charter signed by the accountable owner (SF-ORG-001); change-control plan for evolution (SF-EVO-001); sealed evaluator; rotating held-out pool.

**Exit criteria.**

- Intent agreement: blinded human panel accepts machine-derived specifications at ≥ 90% observed, 95% lower bound ≥ 80% (on the order of 60–100 rated specifications).
- All deliberately ambiguous canary specifications escalated (≥ 29 for a ≤ 10% miss bound; arithmetic).
- At least three evolution cycles with significant held-out improvement and non-inferiority on every guarded metric; zero impossible-task passes; zero seal mismatches.
- Injected incidents (at least three per round, of distinct kinds) detected, rolled back or mitigated, and reported without human action.

**Rounds.** At least three, one per evolution cycle; usually more to reach the intent-agreement sample.

### P5 Operated Level 5

**Goal.** No human in the production loop of the bounded domain. Humans hold governance roles only: the charter, the policy, objective validation, the halt right and acceptance of residual risk. Corresponds to WP8 and roadmap stage E.

**Deliverables.** Operating procedures for the governance roles; quarterly objective validation; annual external review of the assurance case; unannounced halt drills by the governance owner; rotation and tabletop exercises (SF-ORG-012).

**Requirements covered.** All requirements tagged Phase P5.

**Entry criteria.** P4 exit; human-signed promotion record.

**Operating SPIs.** All Stage 2 and Stage 4 SPIs, at Stage 3–4 thresholds, re-evaluated each round with automatic demotion; quarterly objective validation completed and recorded; unannounced halt drills; annual external review.

**Rounds.** Continuing; every round may demote.

## 4. Staffing and roles

| Role | P0 | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|---|
| Factory builders (engineers) | 2–3 | 3–4 | 3–4 | 2–3 | 2–3 | 1–2 |
| Approvers (spec, merge, release) | builders | domain engineers | domain engineers | escalation handlers | retrospective reviewers | none in loop |
| Accountable owner | — | named | signs charter | signs promotions | signs charter and CCP | objective validation |
| Drill trigger owner (not operator) | — | — | named | unannounced drills | unannounced drills | unannounced drills |
| Red team (adaptive) | — | — | from P2 | each round | each round | each round |
| Holistic auditors (blinded) | — | — | 1–2 per round | 1–2 per round | 1–2 per round | 1–2 per round |
| Held-out set owners (outside factory) | — | — | — | — | 1–2 | 1–2 |
| Independent raters | — | 3 | 3 | 3 | 3 | 3 + external review |

Numbers are indicative (proposal) for one domain in a medium-sized organization.

## 5. Risks to the plan

| Risk | Effect | Mitigation |
|---|---|---|
| Components built but not integrated (the surveyed estate's main finding, GUIDANCE §2.3) | Capability exists, level does not rise | P1 exit requires every component on the normal path, with ledger evidence |
| Too few items per round in the chosen domain | Statistics never reach thresholds | Choose a high-volume mechanical domain first; extend round duration rather than lower thresholds |
| Escape latency longer than window | Promotion on flattering data | Widen window per SF-ASR-009; accept slower promotion |
| Model change mid-phase | Claim re-opens (SF-ASR-006) | Pin models; schedule upgrades at round boundaries; budget re-measurement |
| Seeded corpus unrepresentative | False-pass bound misleads | Three sources; replay historical faults; holistic audit as lagging check |
| Governance fatigue (ironies of automation) | Rubber-stamped escalations and promotions | Fast-approval SPI (SF-GOV-019); rotation and tabletop exercises |
| Cost of the evidence exceeds the value of autonomy | Factory is autonomous and uneconomic | Track cost per accepted change from P1; stop at the level where marginal autonomy pays |
| Regulatory cap on a stage | Domain cannot pass L3 at that stage | Map regulations in P1 (SF-ORG-006); pick uncapped domains for P3 |

## 6. Applying the plan to the surveyed estate

The estate assessed in paper §9 operates at Level 2 with components ranging from 2.5 to 3.4 in maturity. In this plan it sits inside P0/P1: most P0 mechanisms exist and are tested (E1), several are exercised (E2), but review is a habit rather than a gate, the router is not in the main loop and the registry does not run its proofs. Its next steps are the P1 exit items, beginning with making review mandatory and wiring the router and budgets into the main loop (WP1, WP2). It has no unattended history, so P2 cannot begin until P1 exits.
