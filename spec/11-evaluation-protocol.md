# 11. Evaluation protocol: a real-model, real-repository benchmark

The external review rated empirical validation lowest of all the work's dimensions (6.5 of 10) and asked for an experiment with real models on real repositories ([GUIDANCE §4](../docs/GUIDANCE.md), last row). This chapter designs that experiment. **It has not been run.** Everything below is a protocol **[P]**; results will be reported against it, including if they are unfavourable.

The protocol answers four questions:

- **Q1 Effectiveness.** On real issues in real repositories, how often does each configuration produce a change that a maintainer would merge?
- **Q2 Oracle quality.** How often do the factory's gates pass a defective change (false pass), by defect category, and how often does a merged change later prove defective (escape)?
- **Q3 Human effort.** How many human interventions, of what kinds and durations, does each configuration need?
- **Q4 Mechanism value.** Which mechanisms (test lock, independent review, mutation gate, review independence kind) change Q1 to Q3, as measured by ablation?

Components exercised: C-EVAL Evaluation Harness (module), C-GATES (module), C-TESTSYN (module), C-TESTLOCK (artifact), C-REVIEW (role), C-POLICY (policy), C-TELEMETRY (artifact), C-LLM (module), C-MODELHOST (service), C-VMRUN (service). GUIDANCE rules implemented: §2.3 (call a case study what it is; this protocol is what would make the claim empirical), §2.7 (name the kind of independence), §2.8 (false passes by category with intervals).

Why this design: automated graders overstate usefulness. About half of grader-passing benchmark patches would not be merged by maintainers [R74]; weak tests inflate resolution rates by about 6 percentage points [R28]; agent success falls sharply from pass@1 to pass^k [R77]; experienced developers were measured slower with AI while believing themselves faster [R76]. The protocol therefore separates the grader from the maintainer, measures consistency, and times human effort rather than asking about it.

## 1. Design overview

```mermaid
flowchart LR
  A["Issue pool<br/>(post-cutoff, real repos)"] --> B["Pre-registered<br/>stratified sample"]
  B --> C["Independent criteria authors<br/>(never see a solution)"]
  C --> D["Sealed hidden tests<br/>+ criteria"]
  B --> E["Configurations K0..K7<br/>(randomized order)"]
  D --> F["Grading: hidden tests"]
  E --> F
  E --> G["Blinded maintainer-style review"]
  E --> H["Seeded defects<br/>per category"]
  F & G & H --> I["Stats plan<br/>(pre-registered)"]
  E --> J["Intervention log"] --> I
  I --> K["Report + reproducibility package"]
```

#### SF-EVL-001 Pre-registration

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Before any configuration is run on any selected issue, the evaluators MUST publish (or seal with a timestamped digest for later publication) a pre-registration that fixes: the repository and issue selection rules and the resulting sample; the configurations and their versions (including model identities and dates); the primary and secondary endpoints; the analysis methods, non-inferiority margins and multiplicity correction; the defect categories and seeded-corpus composition; the latency window; and the stopping rules. Deviations MUST be reported as deviations, with reasons, in the final report.

## 2. Issue selection

#### SF-EVL-002 Repositories and issues

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The sample MUST be drawn from real, actively maintained open-source repositories with a permissive licence, a working test suite that runs in under 30 minutes on a disposable runner, and at least 12 months of merge history. At least 8 repositories across at least 3 languages (proposal) MUST be used, no single repository contributing more than 20% of issues. Issues MUST have been opened after the training cutoff of every model under evaluation (to limit contamination), and MUST be resolved in the repository's history by a human-written change that serves as a reference, or be unresolved at selection time with a maintainer willing to review.

#### SF-EVL-003 Stratification and exclusion

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The sample MUST be stratified by: change category (defect fix, small feature, refactor, dependency update, test addition, documentation-with-code); size of the reference change (bands: ≤ 20, 21–100, 101–400 changed lines); and risk area (touches a prohibited area per SF-GOV-001, or not). Issues MUST be excluded, before any configuration runs, if: they cannot be reproduced; their resolution requires access the configurations do not have (secrets, external services without mocks); they are duplicates; or the reference change is predominantly non-code. Exclusions MUST be logged with reasons. The sample size per stratum MUST follow §6.

## 3. Acceptance criteria and oracles

#### SF-EVL-004 Independent acceptance criteria

*Components:* C-EVAL, C-REVIEW · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

For each issue, acceptance criteria MUST be written by at least one criteria author who has not seen the reference change, any configuration's output, or any discussion of a solution. Criteria authors MUST be experienced engineers in the repository's language. Each criterion MUST have a stable ID and be classed as functional, boundary, error-handling, non-regression or non-functional. A second author MUST review the criteria for clarity (no ambiguity) and validity (consistent, complete, grounded in the issue), recorded as two separate results; disagreements are resolved before any configuration runs. The criteria are then sealed.

#### SF-EVL-005 Hidden tests

*Components:* C-EVAL, C-TESTLOCK · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test

For each issue, hidden tests MUST be written from the sealed criteria, each test linked to a criterion ID, and validated against the reference change (must pass) and against the pre-change code (criteria that describe new behaviour must fail). Hidden tests MUST kill at least one mutant of the code region they target. They MUST be stored outside every configuration's reach and locked by digest; no configuration may read them. Hidden tests are the grader; they are distinct from the tests the factory synthesizes for itself.

## 4. Configurations

| ID | Configuration | Human role | Purpose |
|---|---|---|---|
| K0 | Human baseline: an engineer resolves the issue with normal tools, no agent | Author | Effort, quality and escape baseline |
| K1 | Single agent: one agent in a sandbox, issue text only, one attempt, human reviews | Reviewer (L2) | Common current practice |
| K2 | Factory at L3: spec gate, synthesized and locked tests, layered gates, independent review gate; human approves spec, merge, release | Approver | The pipeline under test |
| K3 | Factory at L4 in shadow: K2 plus merge policy computing a decision; human still decides | Approver, policy shadowed | Shadow agreement and false-pass |
| K4 | Ablation: K2 without the test lock | Approver | Value of the lock |
| K5 | Ablation: K2 without independent review | Approver | Value of review |
| K6 | Ablation: K2 with same-family, same-context review | Approver | Value of review independence |
| K7 | Ablation: K2 without the mutation gate (kill-before-lock) | Approver | Value of mutation adequacy |

#### SF-EVL-006 Configurations are versioned and identical except for the factor

*Components:* C-EVAL, C-LLM, C-MODELHOST · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Each configuration MUST be specified by a manifest listing: model identities and versions (pinned, with the date of the run window), prompts and skills by digest, gate set digest, policy version, budgets and sandbox image digest. Ablations K4 to K7 MUST differ from K2 in exactly one factor. All configurations MUST run within one pre-registered time window (proposal: four weeks) to limit drift of hosted models; any detected model change during the window MUST be recorded and analysed as a covariate.

#### SF-EVL-007 Order, blinding and repetition

*Components:* C-EVAL, C-VMRUN · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Every automated configuration MUST be run on every sampled issue (paired design), in randomized order, on disposable runners with no state carried between runs. To measure consistency, each automated configuration MUST be run k = 3 times per issue (proposal) with independent seeds and fresh contexts, giving pass^3 [R77]. K0 engineers MUST be assigned issues at random, MUST NOT see any configuration's output, and MUST be distinct from criteria authors and from reviewers of the same issue.

## 5. Measurements

### 5.1 Interventions

#### SF-EVL-008 Every human action is logged

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Every human action in every configuration MUST be recorded as a `human_action` ledger event with: issue, configuration, run, action type (approve-spec, edit-spec, approve-plan, approve-merge, reject-merge, approve-release, handle-escalation, edit-code, re-run, abort, answer-question), start and end time, and whether the action changed the outcome. Self-reported effort MUST NOT replace timed records [R76]. The intervention rate is the share of runs with at least one outcome-changing action; mean autonomous run length is computed in items between such actions.

### 5.2 Effectiveness

Three outcomes per run, kept separate:

1. **Grader pass:** all hidden tests pass.
2. **Maintainer acceptance:** blinded maintainer-style reviewers would merge the change as is (see SF-EVL-009).
3. **Holistic quality:** reviewers' ratings for correctness beyond tests, design fit, maintainability and scope discipline (1 to 5 each).

#### SF-EVL-009 Blinded maintainer-style review

*Components:* C-EVAL, C-REVIEW · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Every change that passes the hidden tests, together with the reference change for the same issue, MUST be reviewed by at least two reviewers experienced in the repository, blind to which configuration (or human) produced it, who answer "would you merge this as is?" and rate holistic quality. Reviewer disagreement MUST be resolved by a third reviewer, and inter-rater agreement (Cohen's or Krippendorff's α) reported. The headline effectiveness metric MUST be maintainer acceptance normalized by the acceptance rate of the reference human changes, as in [R74], not the grader pass rate. The gap between grader pass and maintainer acceptance MUST be reported per configuration [R28, R74].

### 5.3 False passes and escapes

#### SF-EVL-010 Seeded defects per category

*Components:* C-EVAL, C-GATES · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis · *Sample:* src/minifactory/falsepass.py::Report

For each configuration with gates (K2 to K7), a seeded-defect corpus MUST be applied: for a sample of passing changes, defects of each category (syntax, logic, boundary, concurrency, security, specification misreading, architectural) are injected into the change before the gates run, from three sources: mutation operators, replayed historical faults from the same repositories, and adversarially crafted defects. The false-pass rate per category is the share of seeded changes that pass every gate. Per-category results MUST be reported with n, the one-sided 95% Clopper–Pearson upper bound and the Wilson interval, and categories with n = 0 as "not measured". The corpus composition MUST be reported.

#### SF-EVL-011 Joint miss rates

*Components:* C-EVAL, C-REVIEW, C-GATES · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

For every pair of verification layers (each gate tier, each reviewer), the protocol MUST report the joint miss rate on the seeded corpus and the ratio of the joint rate to the product of individual miss rates (the correlation penalty) [R39, R41, R44]. K5 and K6 against K2 estimate the marginal contribution of review and of its independence.

#### SF-EVL-012 Escapes after a latency window

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Where changes are actually merged upstream (unresolved issues with willing maintainers), escapes MUST be tracked for a latency window of at least 60 days (proposal) by linking reverts, follow-up fixes and reported defects to the change. For changes not merged upstream, an escape proxy MUST be computed: defects found by an extended hidden test suite written after the run by a second criteria author, plus defects found in maintainer review. Escape and proxy MUST be reported separately and never pooled.

## 6. Statistics plan

| Endpoint | Definition | Analysis |
|---|---|---|
| **Primary** | Normalized maintainer acceptance, K2 versus K1 | Paired by issue; McNemar's exact test; effect as difference in proportions with 95% CI |
| Secondary 1 | Non-inferiority of K2 versus K0 on maintainer acceptance | Margin −10 percentage points (proposal); one-sided 97.5% CI lower bound above margin |
| Secondary 2 | Human time per accepted change, K2 versus K0 and K1 | Paired; Wilcoxon signed-rank; ratio with bootstrap CI |
| Secondary 3 | Per-category false-pass upper bounds, K2 | Clopper–Pearson one-sided 95% |
| Secondary 4 | Ablation effects K4–K7 versus K2 on false-pass and acceptance | Paired; McNemar for acceptance, per-category difference with exact CI |
| Secondary 5 | Shadow agreement K3 | Policy-accept/human-reject share with Wilson CI; Cohen's κ |
| Secondary 6 | pass^3 per configuration | Proportion of issues with all three runs passing; Wilson CI |
| Secondary 7 | Grader-to-maintainer gap | Difference with paired CI |
| Exploratory | Cost per accepted change; strata interactions | Descriptive with intervals |

#### SF-EVL-013 Sample size

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The sample size MUST be justified in the pre-registration. Minimums (proposal): at least 200 issues after exclusions, which gives about 80% power to detect a 12-point difference in paired acceptance under typical discordance (25%) at α = 0.05, and a non-inferiority test with margin 10 points; at least 46 seeded defects per category per configuration for a 10% upper bound with one miss, and 59 per category with zero misses for a 5% bound (Table A in chapter 10). If the budget forces a smaller sample, the pre-registration MUST state the resulting detectable effect and bounds rather than shrink the questions silently.

#### SF-EVL-014 Multiplicity and reporting of all endpoints

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The primary endpoint is tested at α = 0.05. Secondary endpoints MUST be controlled with the Holm procedure (or a pre-registered gatekeeping order). Every pre-registered endpoint MUST be reported whatever its result, with interval estimates; point estimates without intervals MUST NOT appear in the results.

## 7. Threats to validity

| Threat | Type | Mitigation in this protocol | Residual |
|---|---|---|---|
| Contamination: issues or fixes in model training data | Internal | Post-cutoff issues; check for verbatim reference fixes in outputs | Cutoffs are self-reported by vendors |
| Selection bias toward easy issues | External | Pre-registered stratified sampling; exclusions logged | Repositories with good tests are not typical |
| Weak hidden tests | Construct | Kill-at-least-one-mutant rule; validation against reference and pre-change code | Mutants miss some fault classes [R17] |
| Grader overstates quality | Construct | Maintainer acceptance is primary [R74] | Reviewers are not the real maintainers in most cases |
| Rater bias and self-preference | Internal | Blinding to source; human reviewers for primary endpoint; agreement reported | Style may reveal source |
| Model drift during window | Internal | Pinned versions; short window; drift recorded as covariate | Hosted models can change silently |
| Learning effects on human baseline | Internal | Random assignment; engineers do not see outputs | Engineer skill varies |
| Construct validity of "factory at L3" | Construct | Configuration manifests; requirement IDs exercised listed | One implementation stands for the design |
| Single organization running the study | External | Publish package; invite replication | Builder's confirmation bias (GUIDANCE §2.3) |
| Seeded defects unrepresentative | Construct | Three sources; composition reported | No method shows representativeness |
| Short escape window | Internal | 60-day window plus proxy | Late escapes missed |
| Hawthorne effect on interventions | Internal | Timed logs, not self-report | Engineers know they are observed |

#### SF-EVL-015 Threats are reported with the results

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The report MUST include the threats table above, updated with what actually happened (for example detected contamination, model changes, exclusions), and MUST state which conclusions the residual threats limit.

## 8. Reporting and reproducibility

#### SF-EVL-016 Report template

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The report MUST contain, in this order: (1) the pre-registration and every deviation; (2) the sample: repositories (by public identifier), issues, strata counts and exclusions; (3) configuration manifests; (4) the primary endpoint with interval; (5) every secondary endpoint with interval; (6) per-category false-pass table per configuration, including "not measured" cells; (7) joint-miss table; (8) intervention table by action type, count and time; (9) grader-to-maintainer gap; (10) cost per accepted change; (11) threats to validity; (12) a plain statement of what the results do and do not show about the levels in this specification, with each claim labelled demonstrated, plausible or speculative.

#### SF-EVL-017 Reproducibility package

*Components:* C-EVAL, C-TELEMETRY, C-VMRUN · *Nature:* artifact, module, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

The evaluators MUST publish a package containing: the issue list with repository commits; sealed criteria and hidden tests (after the study); configuration manifests and runner images by digest; the seeded-defect corpora and their generators; the full ledger of every run (with any personal data of participants removed); the analysis scripts; and a single command that recomputes every table from the ledger. An independent party MUST be able to recompute every reported number from the package without contacting the authors.

#### SF-EVL-018 Human participants

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Human participants (engineers, criteria authors, reviewers) MUST give informed consent, MUST be compensated for their time, and MUST be identified in published data only by study pseudonyms. Where an ethics review process applies, its approval MUST be obtained before recruitment.

## 9. Relation to level claims

The benchmark measures configurations on a fixed sample; it does not by itself establish a level for any domain. A level claim needs the operational record of chapter 10 in the claiming organization's own domain. The benchmark's role is different: it tests the specification's central hypotheses (that locked, criterion-linked, mutation-adequate tests and evidence-independent review reduce false passes and escapes without unacceptable human effort) on work the authors did not choose, against a human baseline. Its results SHOULD be used to set the initial thresholds of chapter 10 in place of the current proposals.

## 10. Open issues

1. **Maintainer proxies.** Most reviewers will not be the repository's actual maintainers; normalization by reference-change acceptance reduces but does not remove this.
2. **Cost.** 200 issues × 7 automated configurations × 3 repetitions is 4,200 runs plus seeded-defect runs and about 400 hours of human review (estimate). A smaller pilot (proposal: 30 issues, K1, K2, K5) SHOULD precede the full study to estimate discordance and effort.
3. **Prompt injection.** The protocol does not test adversarial content in issues; a separate red-team study is specified in chapter 05.
4. **L4 operation.** K3 is shadow only; actual policy merging upstream would require maintainers to delegate merge authority, which is outside this protocol.
