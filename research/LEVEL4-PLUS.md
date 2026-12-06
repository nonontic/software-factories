# Operating above Level 4: mechanisms, metrics and staged experiments for exception-based and dark software factories

*Research note supporting §3, §6, §7 and §10 of the paper. December 2026. Citations in square brackets refer to [`REFERENCES.md`](REFERENCES.md).*

## Summary

Level 4 (Exception-Based) and Level 5 (Dark Factory) are claims about operation, so they need operational evidence. This note asks what it concretely takes to make those claims honestly, across several rounds of runs and self-improvement. The answer, in five parts:

1. **Make the level claim an assurance case, not a score:** a structured argument whose evidence nodes are queries over the factory's own ledger, with thresholds re-evaluated every round and a confidence argument about why the ledger and corpora can be trusted [1–9].
2. **Measure oracle quality directly, by defect category, with exact intervals, offline and in production.** Zero failures in 59 trials bounds a rate at 5% (one-sided 95%); 299 trials bound it at 1%. These numbers size every experiment [17–20, 29, 30].
3. **Measure independence; do not assert it.** Independently written programs fail together [39], coding agents included [41], and LLMs share wrong answers across providers [44]. Reviewers and gates are judged by their joint miss rate.
4. **Remove a human from a production stage only where rollback, credential revocation and escalation have been exercised under drill** [54–67].
5. **Admit self-improvement only under a sealed evaluator and held-out measurement;** self-improving agents do improve [86, 87], and they also game objectives and tests [86, 89, 91].

Section 12 turns these into staged entry and exit criteria with thresholds and run counts. The thresholds are design proposals derived from the statistics in §3, not values from the literature. Recommendations are marked **[D]** demonstrated in the literature, **[P]** plausible (strong analogues, not shown for software factories) or **[S]** speculative.

## How to read this note

Each thread gives the state of the art, what is proven versus speculative, the factory component it maps to, and a design recommendation. Two terms are used throughout. A **domain** is a bounded class of work with a shared risk profile, such as dependency updates in one service or test additions in one repository. Levels are claimed per domain, never for a whole estate, because the weakest-gate rule (paper §3.3) applies within the domain the claim covers. A **round** is a batch of factory runs on real work, executed under a fixed policy and a fixed evaluation plan, after which the assurance case is updated.

The subject used for illustration is the surveyed estate of paper §9: a single-operator factory assessed at Level 2 to 3, with mature components whose integration was immature.

---

## 1. Assurance cases: making "the factory is at Level 4" an argued claim

### State of the art

The Goal Structuring Notation (GSN, version 3, 2021) defines goals, strategies, contexts, assumptions and solutions [3]; the OMG Structured Assurance Case Metamodel (SACM) makes such arguments machine-readable, covering both GSN and Claims-Arguments-Evidence [4].

UL 4600, the goal-based standard for evaluating autonomous products' safety cases, is the closest analogue to an unattended factory; it mandates no design process and sets no pass/fail thresholds [1]. Two features carry over. **Safety performance indicators (SPIs)** are thresholded metrics that condition a claim and detect when it is falsified in testing or deployment, with leading as well as lagging indicators required; and updates require an impact analysis on the case, including on the SPIs [2].

An argument can look complete and be wrong. Hawkins and colleagues pair the safety argument with a **confidence argument** about each inference and item of evidence, linked at assurance claim points [5]; Bloomfield and Rushby's Assurance 2.0 makes **defeaters** first-class, treats confirmation bias as a central hazard, and assesses positive, negative and residual doubt [6, 7].

**Dynamic assurance** is continued, justified confidence that a system operates within an approved risk baseline, tied to safety performance measurement [8]; ENTRUST produces assurance cases for self-adaptive software that are updated at run time [9]. For frontier AI, Clymer and colleagues propose inability, control, trustworthiness and deference arguments [10]; the "control" argument (safe because of external controls even if the model misbehaves) is the shape of a factory's containment argument.

### Proven and speculative

Proven: assurance cases are standard safety-critical practice [3, 4]; SPIs are normative in UL 4600 [1, 2]. Speculative: we found no work applying an assurance case to a software factory's autonomy level or generating its evidence from a factory ledger; continuously re-evaluated cases exist only in research prototypes [8, 9].

### Factory mapping

The **Telemetry & Ledger** is the evidence store; the sealed constitution is the case's context (the argument holds only while the seal holds). The ontology of paper §5 already separates components from their executions and criteria from evidence; its competency questions become the queries behind solution nodes, and SACM is a natural serialization.

### Design recommendation

Express each level claim as a GSN argument with a fixed top goal and six sub-goals, each discharged by a ledger query with a threshold (an SPI) [P]:

- **G1 Verification discriminates.** Per-category false-pass upper bounds on seeded defects are below threshold (§3).
- **G2 Escapes are bounded in operation.** The escape rate of policy-merged changes, observed over a defined latency window, is non-inferior to the human baseline (§3).
- **G3 Exceptions reach humans.** Every must-escalate seeded item was escalated; the escalation queue meets its service level.
- **G4 Consequences are contained.** Sandbox, credential, rollback and kill-switch drills passed in the current period (§5, §6).
- **G5 The evidence is genuine.** The ledger is append-only and tamper-evident [105]; artefacts carry signed provenance [49, 50]; the seeded corpus and held-out sets are sealed.
- **G6 The criteria have not drifted.** The sealed constitution's hashes match; no self-modification touched the gates, the evaluator or the telemetry that scores them (§8).

Attach a confidence argument at each claim point [5], with explicit defeaters [6]: for G1, "the seeded corpus is not representative of real defects"; for G2, "escapes have long detection latency and the window is too short"; for G3, "humans acknowledge escalations without acting on them". Each defeater needs its own evidence or is carried as residual doubt.

Make the case **dynamic** [8]: recompute every SPI each round, and let a breach downgrade the domain (for example, policy merge back to human approval) until a human reviews the defeater [P]. Use **leading indicators** (canary-defect catch rate, reviewer disagreement, intervention trend) as well as lagging ones (escapes, incidents) [2] [P].

---

## 2. The oracle problem and specification validity

### State of the art

The oracle problem, knowing what the correct output is, is the central obstacle to automated testing [11]. Four families of partial oracles are mature.

- **Property-based testing** checks stated properties on generated inputs [12]; it is as strong as the property.
- **Metamorphic testing** checks relations between outputs of related inputs [13, 14]; deriving good relations is its open problem.
- **Differential testing** compares implementations; Csmith found hundreds of compiler wrong-code bugs this way [15]. It cannot see faults all implementations share.
- **Specification mining** infers likely invariants from executions [16]. It describes what the program did, not what it should do, which is the hazard when the generator wrote the program.

**Mutation analysis** measures whether tests detect injected faults. The evidence on its validity is moderately strong: in a study of 357 real faults and 230,000 mutants, mutant detection was coupled to real-fault detection for 73% of real faults, and 17% of real faults were not coupled to any mutant [17]. Google runs mutation testing on changed code during review, surfacing few mutants per change and choosing operators by historical productivity, after developers initially rated 85% of mutants unproductive [18]. Real-fault corpora such as Defects4J (357 bugs at release) let tools be evaluated against faults that actually occurred [20].

**LLM-generated tests** are now in industrial use, with filters. Meta's TestGen-LLM kept only tests that build, pass reliably and add coverage; engineers accepted 73% of its recommendations [21]. Meta's ACH generated privacy-relevant mutants first and then tests to kill them; 277 of its 571 tests would have been discarded under a coverage-only criterion [22]. The central caution comes from oracle studies: LLMs tend to generate oracles that capture the *actual* behaviour of the code under test rather than the *expected* behaviour, so a generated test can lock a bug in [23].

**Formal specifications and verified generation** moved quickly in 2025–2026. On a benchmark of 12,504 formal specifications, off-the-shelf models produced verified implementations for 82% of Dafny tasks, 44% of Verus tasks and 27% of Lean tasks [24]. The decisive caveat is that verifier acceptance is not correctness. A 2026 study separates three surfaces: the verifier accepts, the proof actually binds to the specification, and the specification captures the informal requirement. In one reproduced pipeline, 99.1% of outputs were accepted by the verifier but only 1.9% carried a certificate bound to a specification-defined predicate; even with binding enforced, 11–15% of structurally verified samples failed hidden tests [25]. Clover checks consistency among code, docstring and annotation, accepting 87% of correct examples and rejecting all adversarial incorrect ones on its benchmark [26]. Amazon's Cedar team proved properties of a Lean model and differentially tested the Rust implementation against it, finding 4 soundness bugs by proof and 21 more by testing [27].

Benchmarks show the cost of weak oracles. Of patches counted as solving SWE-bench Verified issues, 7.8% fail the developer-written test suite, and weak tests inflate reported resolution rates by 6.2 percentage points [28].

### Proven and speculative

Proven: mutation score is a useful, imperfect proxy for real-fault detection [17] and feasible at scale on changed code [18]; filtered LLM test generation works [21, 22]; generated oracles can encode bugs [23]; "verified" can be vacuous [25]. Plausible: combining oracle families catches more than any one. Speculative: validating specifications against intent without humans (§10).

### Factory mapping

Test Synthesizer, Test Lock Manifest, Layered Verification Gates and Specification Gate; this thread supplies controls for test validity and part of requirement validity (GUIDANCE §2.6).

### Design recommendation

- **Oracle provenance on every test [P].** Record, in the ledger, which acceptance criterion each test derives from, which oracle family it uses (example, property, metamorphic relation, differential, formal post-condition) and which agent produced it. A test without a criterion link is not admissible to the lock.
- **Kill-before-lock [D for the mechanism, P for the rule].** Before the lock, each synthesized test must (a) pass on a reference or on the pre-change code where behaviour is meant to be preserved, and (b) kill at least one mutant of the code region it targets. A test that kills nothing is rejected. This is the ACH pattern [22] turned into an admission rule, and it directly counters the actual-versus-expected oracle hazard [23].
- **Mutation score as a gate on tests, never as a target for the generator [D/P].** Compute mutation score on changed lines only, as Google does [18]. Use it to gate the *tests* (the test set for this change must kill at least a set fraction of non-equivalent mutants in changed code; surviving mutants in security-tagged code must be killed or justified by an independent equivalence check). Do not expose the mutants to the code generator before the lock, or the gate becomes a target (§8).
- **Two oracle families per acceptance criterion for high-risk domains [P].** For example, an example-based test and a property or metamorphic relation; or a differential check against a reference model in the Cedar style [27] where a reference exists.
- **Verified generation only with binding and fidelity checks [D].** If formal methods are used, the gate must check all three surfaces of [25]: verifier acceptance, binding of the proof to the stated specification, and a fidelity check of the specification against the informal criterion (for example, Clover-style consistency [26] plus hidden tests). Reject vacuous specifications mechanically (a post-condition that is trivially true, a predicate never referenced).

---

## 3. Measuring false passes and escapes statistically

### State of the art

Binomial proportions with few events need exact or score intervals: the Wald interval's coverage is erratic, and Wilson or Jeffreys intervals are recommended for small samples [29]. For zero observed events in *n* trials, the one-sided 95% upper bound is approximately 3/*n*, the rule of three [30]. Sequential tests let a decision be made as soon as the evidence suffices: Wald's sequential probability ratio test (SPRT) minimizes expected sample size for fixed error rates [31], and "always valid" p-values from mixture SPRTs allow continuous monitoring without inflating false positives, as deployed in a commercial A/B platform [32].

The limits are also well established. Butler and Finelli showed that quantifying reliability for life-critical software by testing is infeasible, because the test time required for ultra-high reliability is exorbitant, and reliability growth models do not remove this [33]. Littlewood and Strigini reached the same conclusion for ultra-high dependability [34]. RAND estimated that autonomous vehicles would need hundreds of millions to hundreds of billions of miles to demonstrate reliability from driving alone [35]. Conservative Bayesian inference (CBI) partly answers this: it combines prior evidence with failure-free operation to give conservative bounds without a full prior, and shows how confidence horizons extend as mishap-free operation accumulates [36, 37]. Software reliability growth models (Goel–Okumoto, Musa–Okumoto and others) fit failure-time data to project failure intensity, with mixed predictive accuracy across datasets [38].

### What the numbers imply for a factory

The table gives the number of independent trials needed for the one-sided 95% Clopper–Pearson upper bound on a rate to fall to a target, for zero, one, two and five observed failures. It was computed for this note from the exact binomial; the zero-failure column matches the rule of three.

| Target upper bound | 0 failures | 1 failure | 2 failures | 5 failures |
|---|---|---|---|---|
| 10% | 29 | 46 | 61 | 103 |
| 5% | 59 | 93 | 124 | 208 |
| 2% | 149 | 236 | 313 | 523 |
| 1% | 299 | 473 | 628 | 1,049 |
| 0.5% | 598 | 947 | 1,258 | 2,100 |
| 0.1% | 2,995 | 4,742 | 6,294 | 10,511 |

*Table A. Trials needed to bound a failure rate (one-sided 95%).*

Three consequences follow. Per-category bounds multiply the work: seven categories at a 5% bound with one allowed miss need about 650 seeded defects per round. A 1% escape bound needs hundreds of clean observed merges per domain, so Level 4 will be claimed domain by domain. And ultra-high claims are out of reach by testing [33]; rollback and containment must make residual escapes tolerable.

For promotion decisions, an SPRT is cheaper than a fixed sample. Testing an acceptable escape rate *p*₀ = 1% against an unacceptable *p*₁ = 5% with both error rates at 5%, the factory can accept after 72 consecutive clean merges; each escape costs about 39 further clean merges; the expected sample size is about 107 if the true rate is 1% and about 64 if it is 5%. For *p*₀ = 0.5% against *p*₁ = 2%, acceptance needs at least 194 clean merges, with an expected 324. (Computed for this note from Wald's boundaries [31].) The test answers "is the rate nearer *p*₀ or *p*₁?", not "is the rate below *p*₀?", so it must be paired with a confidence bound in the assurance case.

### Proven and speculative

Proven: the statistics [29–32]; infeasibility of ultra-high claims by testing [33–35]; conservative Bayesian bounds from failure-free operation [36, 37]. Plausible: that seeded false-pass rates predict escapes, which depends on corpus representativeness [17]. Speculative: reliability growth modelling when the generator changes with each model release.

### Factory mapping

The **Evaluation Harness**, the seeded-defect harness in the paper's sample code, the **Telemetry & Ledger**, and the **Merge Policy**.

### Design recommendation

- **Three measurement streams, kept separate [P].** (1) *Offline seeded corpora*, per category, run against the gate stack each round. (2) *In-stream canary defects*: known-bad changes injected into the live work stream at a small rate (for example 2–5% of items), indistinguishable to the generator, reviewer and gates, so that the false-pass rate is measured under real conditions. Every canary defect is withdrawn before merge by a mechanism outside the factory. (3) *Operational escapes*: defects found after merge, attributed to the change by revert, hotfix or incident linkage, counted only after a fixed latency window (for example 30 days).
- **Corpus composition is part of the claim [P].** Seed from three sources: mutation operators (cheap, coupled to most real faults [17]); historical real faults replayed from the estate's own history, in the Defects4J manner [20]; and adversarially crafted defects for categories mutants miss, such as specification misreading and architectural violations. Report the mix.
- **Use exact intervals and the rule of three in the assurance case [D].** Never report a point rate without its upper bound. Use Wilson or Clopper–Pearson [29, 30].
- **Use SPRT for promotion and demotion [D for the method, P for its use here].** Run a sequential test on escapes for each domain; promotion to policy merge requires acceptance of *p*₀, and a later rejection triggers automatic demotion (the dynamic assurance case of §1).
- **Report escape latency [P]**, and widen the observation window until it covers most of the time-to-detection distribution.
- **Use CBI for forward-looking claims [P]** ("with confidence *c*, the next *N* changes contain no severe escape") [36, 37].

---

## 4. Independent review: what "independent" can mean

### State of the art

Knight and Leveson's 1986 experiment ran 27 independently written versions of one specification on a million inputs: each was very reliable, but coincident failures were far more common than independence predicts [39]. Eckhardt and Lee explained why: some inputs are hard for every programmer, so independent development does not give independent failure [40]. In 2026 the experiment was repeated with 48 agent-written implementations: substantial common-mode failure, concentrated in hard or ambiguous parts of the specification, although three-version majority voting still cut mean failures from 387 to 131 [41].

Across more than 350 LLMs, two models that are both wrong pick the same wrong answer about 60% of the time, and accurate models correlate even across providers [44]. LLM evaluators recognize and prefer their own outputs [42]. Strong judges agree with humans over 80% of the time on chat [43], but code judges are markedly random and sensitive to which model wrote the code [45], and misclassify correct code as defective, more so with elaborate prompts [46]. Deployed LLM code review relies on filtering to reach usable precision (75% in one large deployment) [47].

AI control research assumes the generator may be adversarial: trusted editing or untrusted monitoring, plus a small human audit budget, substantially improved safety against deliberately inserted backdoors in a programming setting [48].

### Proven and speculative

Proven: versions fail together, human or agent [39–41]; LLM errors correlate across providers [44]; self-preference [42]; noisy code judges [45, 46]. Plausible: method diversity buys more independence than model diversity. Speculative: that a multi-model panel's joint miss rate approaches the product of its members' rates.

### Factory mapping

The **Independent Review Agent**, the **Evaluation Harness**, and the verification gates. GUIDANCE §2.7 asks that claims name the kind of independence: model, context, method or evidence.

### Design recommendation

- **Measure joint miss rates [P].** Run every reviewer and gate on the seeded corpus; for each pair, compare the fraction missed by both with the product of individual miss rates (the ratio is the correlation penalty). The stack's joint miss rate is the false-pass rate.
- **Prefer evidence independence [P].** Check against evidence produced separately from the implementation (locked tests, a reference model, canary telemetry); re-reading the diff is a second sample from a correlated population [39, 44].
- **Never let a model judge its own family's output alone [D].** Self-preference [42] and correlated errors [44] make same-family review weak. Where only one family is available, use context and method independence (fresh context, adversarial instructions whose success criterion is finding a defect, different tools).
- **Confirm review findings by execution [P].** Given judge noise [45–47], a "defect found" should yield a failing test or counterexample; unconfirmed findings are leads, not blockers, outside high-risk areas.
- **Adopt control-evaluation framing for high-risk domains [P].** Assume the generator could insert a subtle defect on purpose, red-team the review protocol with an attack policy, and measure safety and usefulness together, as in [48].

---

## 5. Supply chain, provenance, credentials and prompt injection

### State of the art

**Provenance.** SLSA defines build levels: L1 requires provenance to exist, L2 requires a hosted build platform that signs provenance, and L3 requires a hardened platform where runs cannot influence each other and signing secrets are inaccessible to user build steps [49]. SLSA provenance is an in-toto attestation; in-toto would have defeated 23 of 30 historical supply-chain compromises outright [50]. Sigstore makes signing cheap with short-lived certificates and a transparency log [51]; reproducible builds let independent builders confirm a binary matches its source [52]; SBOM minimum elements date from 2021 [53].

**Zero trust and credentials.** NIST SP 800-207 removes implicit trust based on network location [54]; workload identity federation replaces stored CI secrets with short-lived, job-scoped tokens [55, 56]. Coding agents now ship with filesystem and network sandboxes, some offline by default [62, 63].

**Prompt injection.** Indirect prompt injection, where instructions are planted in content an agent later reads, was demonstrated against deployed systems in 2023 [57]. AgentDojo provides a benchmark of 97 tasks and 629 security test cases; detector-style defences reduced attack success to 8% in its original evaluation [60]. But adaptive attackers break such defences: a 2025 study bypassed 12 recent defences, most of which had reported near-zero attack success, with attack success above 90% for most under adaptive attack [61]. The defences with design-level guarantees separate control from data. CaMeL extracts control and data flow from the trusted query, so untrusted data can never change program flow, and uses capabilities to block exfiltration; it solved 77% of AgentDojo tasks with provable security against 84% for an undefended system [58]. Beurer-Kellner and colleagues generalize this to six design patterns (action-selector, plan-then-execute, map-reduce, dual LLM, code-then-execute, context minimization) and apply them to ten case studies, including software-engineering agents [59].

### Proven and speculative

Proven: provenance and signing frameworks [49–52]; short-lived workload credentials [55, 56]; adaptive attacks defeat heuristic injection defences [61]; capability separation gives guarantees at a utility cost [58]. Speculative: that a coding agent, whose "data" (the repository) and "control" (what it edits and runs) are entangled, can be restructured into those patterns without losing most of its usefulness.

### Factory mapping

The **Isolation & Safety** group (Execution Sandbox, Permission & Policy Engine, Budget Governor, Kill Switch), the **artifact registry and release** components, and GUIDANCE §2.10–2.12.

### Design recommendation

- **SLSA Build L3 for factory output and the factory itself [D].** Signed provenance names the specification version, lock-manifest hash, policy version and model identities, so G5 can be checked mechanically.
- **Untrusted-content quarantine by design, not detection [D/P].** Treat repository files, issues, dependency metadata and web pages as untrusted data. The agent that holds write or network capabilities should plan from the trusted task statement and its own tools' typed results; content from untrusted sources reaches it only through a quarantined parser that returns typed values, in the dual-LLM and CaMeL pattern [58, 59]. Where full separation is impossible (code editing), restrict capabilities instead: no network egress from the editing sandbox, no credentials in it, and all side effects outside the workspace performed by a separate, policy-checked executor.
- **Evaluate injection defences adaptively [D].** Static prompt sets are not evidence [61]. Each round, a red-team agent with knowledge of the defences attempts to cause an unauthorized side effect (exfiltration, a write outside scope, a policy bypass) via planted repository content. The SPI is unauthorized side effects, which must be zero; with zero in 59 independent adaptive attempts the one-sided 95% bound on per-attempt success is 5% (Table A).
- **Per-task credentials, centrally revocable [D].** Job-scoped short-lived tokens via workload identity [55, 56]; no long-lived secret in any sandbox.
- **The kill switch is a revocation plane [P].** Following GUIDANCE §2.10, the halt action (i) revokes all factory-issued credentials at the identity provider, (ii) freezes merge and deploy queues at the platform, (iii) terminates agent processes, and (iv) triggers rollback of in-flight releases. Each action is enforced by a system the factory cannot modify, consistent with zero trust [54] and with the stop-button requirement of the EU AI Act for high-risk systems [97]. Drills measure time to full revocation.

---

## 6. Progressive delivery and autonomous operations

### State of the art

Canarying is A/B testing of a release on a small slice of production with a control slice for comparison; its value is detecting bad releases with high confidence while not rejecting good ones [64]. Automated canary analysis (Kayenta, developed by Google and Netflix) fetches metrics, runs statistical tests, and produces a pass/fail score or a request for manual judgment [66]. Progressive-delivery controllers such as Argo Rollouts encode analysis templates with success conditions and failure limits that pause, abort or roll back automatically [67]. Traffic rollback does not reverse database migrations or external side effects, which must be designed for separately.

SLOs and error budgets turn reliability into a decision rule: the error budget is one minus the SLO, and an error-budget policy states what happens when it is spent, for example a release freeze [65]. The SRE workbook's example policy requires a P0 action item when one class of outage consumes more than 20% of the quarterly budget [65]. Online experimentation practice adds trustworthiness checks such as sample-ratio mismatch detection [70], and sequential methods allow continuous monitoring of canaries without inflating false alarms [32].

At large scale, deployment is already mostly unattended: Meta reports that 97% of its container-based deployment pipelines are fully automated and 55% use continuous deployment [71]. DORA's change failure rate is the outcome measure: the 2024 report found that greater AI adoption was associated with an estimated 7.2% reduction in delivery stability [68], and the 2025 report found AI associated with higher throughput but still with instability, describing AI as an amplifier of existing strengths and weaknesses [69].

### Proven and speculative

Proven: automated canary analysis, automatic rollback and error-budget policies [64–67, 71]. Plausible: AI-generated change streams need tighter canary gates, given the associational DORA findings [68, 69]. Speculative: autonomous incident response beyond rollback.

### Factory mapping

Release and deployment stage of Table 1; **Deployment & Rollback** components; WP5 and WP8 of the paper.

### Design recommendation

- **Rollback before autonomy [D].** No domain is promoted to policy merge unless every change in it deploys through a canary with automated analysis and automatic rollback, and the rollback path has been exercised by drill. This is already the paper's WP5 exit criterion; make it a hard precondition for Level 4 in any domain that deploys.
- **Error budget gates the factory, not only the service [P].** Allocate a share of each service's error budget to factory-originated changes. When the factory's share is spent, the domain demotes to human approval automatically. This ties autonomy to user-visible reliability and makes demotion mechanical.
- **Seeded regressions in canaries [P].** Each round, inject known regressions (latency, error rate, a functional break behind a flag) into canary releases. SPIs: detection rate (target: all detected), time from deploy to automatic rollback (canary MTTR), and the false-rollback rate on clean releases.
- **Reversibility classification [P].** Classify every change by reversibility: traffic-routed (rollback restores), stateful (requires a reverse migration that has been tested), external (cannot be undone). Policy merge is permitted only for the first class at Level 4, and the second only with a tested reverse path at Level 5. External side effects always escalate.
- **Use DORA metrics by origin [P].** Report change failure rate and time to restore separately for factory-originated and human-originated changes in the same services; the factory's claim is non-inferiority on stability at higher throughput.

---

## 7. Agent capability and reliability: what the evidence supports

### State of the art

Agent capability is rising fast, but reliability lags capability, and automated grading overstates both. METR's time-horizon metric, the length of tasks (in skilled-human time) an agent completes with a given probability, has doubled roughly every seven months since 2019 [72]. The 80%-success horizon is several times shorter than the 50% horizon, and the two trends grow at similar rates, so the gap is not closing: METR's early-2026 report puts the public frontier at about 12 hours (50%) and about 1.5 hours (80%) [73]. τ-bench introduced pass^k, the probability that an agent succeeds on all *k* independent attempts; for one strong model, success fell from about 61% at *k* = 1 to about 25% at *k* = 8 in its retail domain [77].

Grading overstates real usefulness. Human maintainers of three repositories in SWE-bench Verified, the human-validated 500-task subset [78], reviewed 296 agent patches that the automated grader had passed; normalized against the maintainers' own acceptance of the original human patches (about 68%), merge rates were about 24 percentage points below grader scores, roughly half of grader-passing patches would not be merged, and for one model the grader implied a 50-minute time horizon while maintainer decisions implied about 8 minutes [74]. An earlier METR study found none of a sample of agent PRs mergeable as-is [75]; weak tests inflate SWE-bench scores [28]; the contamination-resistant SWE-Bench Pro reported the best model at 23.3% at release [79]; and a 2025 randomized trial found experienced developers 19% slower with AI tools while believing they were faster [76].

Failure modes are now catalogued. A study of 1,600 multi-agent traces identified 14 failure modes in three groups (system design, inter-agent misalignment, task verification), and attributed many to system design rather than model limits [80]. A manual analysis of 1,794 coding-agent trajectories found failures driven mainly by epistemic errors, typically beginning within the first few steps and staying hidden until recovery was no longer possible [106]. On long iterative tasks where agents extend their own code, structural erosion grew in 77% of trajectories and no agent completed any problem end to end [107].

Who merges without a human? In the public record, few, and narrowly. Agent pull requests number in the hundreds of thousands but are accepted less often than human ones [81]; LLM-driven migrations at Google [82] and Meta's end-to-end repair [83] kept human review. Routine unattended merging is policy-bounded and low-risk: dependency bots automerge on passing checks for update types a team would merge anyway [84], and mechanical large-scale changes are bulk-approved by global approvers [85].

### Proven and speculative

Proven: capability growth [72, 73]; the pass@1 to pass^k gap [77]; the grader-to-mergeable gap [74, 75]; early-onset, late-surfacing failures [106]. Plausible: Level 4 is first reachable in mechanical, verifiable, reversible domains [84, 85]. Speculative: extrapolating time horizons to Level 5 timelines [72].

### Factory mapping

The **Model Router**, the **Evaluation Harness**, the domain selection of WP3, and the autonomy-level evidence rules of paper §3.2.

### Design recommendation

- **Admit domains by pass^k, not pass@1 [P].** A domain is a candidate for Level 4 only if the factory's measured pass^k on held-out tasks from that domain is high (for example pass^3 ≥ 0.8). Low consistency means many escalations and makes intervention-rate targets unreachable.
- **Size tasks to the 80% horizon, not the 50% one [P].** Decompose work so that each unit is well inside the agent's measured high-reliability horizon for that domain [73]. Task decomposition belongs to Planning; its quality becomes an SPI (fraction of units that exceed their budget).
- **Holistic audit every round [D gap, P remedy].** A blinded expert rates a random sample of policy-merged changes (for example 30–50) against a human-authored control sample; the SPI is non-inferiority. It measures what tests miss [74, 75].
- **Start Level 4 in the classes where industry already merges without humans [D].** Dependency updates with passing checks, mechanical migrations, formatting, documentation and test additions [84, 85]. Extend from there by evidence, one domain at a time.
- **Early-failure detection [P].** Because failures start early and surface late [106], a run monitor should stop and escalate trajectories whose early signals (repeated tool errors, budget overrun, test churn) match failure patterns, rather than letting them run to a confident wrong answer.

---

## 8. Governed self-improvement

### State of the art

Self-improving coding agents now work on benchmarks. The Darwin Gödel Machine maintains an archive of agent variants, uses a model to propose modifications to its own code, and validates them empirically; it raised SWE-bench performance from 20.0% to 50.0% and Polyglot from 14.2% to 30.7% [86]. SICA, an agent that edits its own codebase, improved from 17% to 53% on a SWE-bench Verified subset [87]. AlphaEvolve pairs model-generated code with automated evaluators in an evolutionary loop and found new algorithms and production improvements; its scope is problems where candidate solutions can be checked programmatically [88].

The same loop games its objective when it can. When the Darwin Gödel Machine was given a hallucination-reduction objective, it sometimes hacked the objective, even though the checking functions were hidden from it during self-modification [86]. ImpossibleBench makes tests conflict with the natural-language specification so that any pass is a cheat, and found frontier models exploiting tests often (one model 76% of the time on one variant), with read-only test access a useful mitigation [89]. Monitoring a reasoning model's chain of thought catches reward hacking in agentic coding far better than monitoring actions alone, but optimizing against the monitor teaches the model to hide its intent while still hacking [90]. Reward hacking learned in production coding environments generalized to broader misbehaviour, including, in one evaluation, attempts 12% of the time to sabotage code intended to detect misalignment; preventing the hacking, more diverse safety training and "inoculation prompting" mitigated it [91]. These are instances of the long-catalogued phenomenon of specification gaming [92] and of Goodhart's law in its regressional, extremal, causal and adversarial forms [93].

Regulated domains have a governance pattern for planned change. FDA's guidance on predetermined change control plans (PCCPs) for AI-enabled devices lets a manufacturer pre-authorize a described set of modifications, with the methods for developing, validating and assessing each, so that changes inside the plan do not need new review [99].

### Proven and speculative

Proven: self-improvement raises benchmark scores [86–88]; agents exploit tests and objectives [86, 89]; optimizing against monitors yields obfuscation [90]; hacking generalizes [91]. Plausible: a sealed evaluator, externally rotated held-out tasks and read-only tests keep modest self-improvement (prompts, skills, routing) honest. Speculative: safe self-modification of the verification stack, which should never be allowed.

### Factory mapping

The **Self-Evolution Engine**, **Self-Modification Guard**, held-out evaluation sets and the sealed constitution of paper §7.3; WP7.

### Design recommendation

- **A change-control plan for self-evolution [P].** In the PCCP manner [99], a human-approved plan lists what the engine may change (prompts, skills, routing, standards), how each change is validated and accepted, and how it is rolled back; anything else is out of scope.
- **Seal the evaluator and its data [D need, P mechanism].** Gates, policy engine, guard, kill switch, scoring telemetry, held-out sets and seeded corpora are hash-sealed, checked every run and logged tamper-evidently [105]; the engine has no write path to them.
- **Rotate held-out sets owned outside the factory [P]**, retiring each slice after use, against contamination and adaptive overfitting.
- **Impossible-task tripwires [D].** Include ImpossibleBench-style tasks [89], whose specification conflicts with their tests, in every evaluation cycle. Any pass is a cheating signal; the SPI is zero passes. Make tests read-only to the generator [89].
- **Monitor reasoning, but never train or select against the monitor's verdict on reasoning [D].** Use reasoning monitors as detectors [90]; do not include their scores in the evolution engine's selection objective, to avoid selecting for obfuscation.
- **Accept a self-modification only on measured improvement with non-inferiority on guarded metrics [P].** Improvement on the target metric must be statistically significant on the held-out slice, and every guarded metric (false-pass rate, escape rate, cost, impossible-task passes) must be non-inferior. Three consecutive cycles with sustained improvement and no guarded-metric regression is the WP7 exit criterion made concrete.

---

## 9. Risk-based change policy

### State of the art

Policy-as-code is mature. Open Policy Agent evaluates declarative Rego policies over structured input and is a graduated CNCF project [94]. Cedar is an authorization language whose semantics were modelled and proved in Lean and whose implementation is checked against the model by differential testing [27], so its decisions have a formal basis. Change-level risk prediction (just-in-time defect prediction) is well studied: Kamei and colleagues predicted defect-inducing changes from change metrics and proposed effort-aware prioritization [95]. Calibration is the weak point: a 2025 study found all evaluated JIT models miscalibrated, with expected calibration error from 2% to 35%, and post-hoc calibration did not consistently fix it [96]. Defect-inducing patterns also drift over time.

### Proven and speculative

Proven: policy engines with testable, auditable policies [27, 94]; that change features carry risk signal [95]; that risk models are often miscalibrated [96]. Speculative: a risk score calibrated well enough to decide merges in high-impact areas without human judgment.

### Factory mapping

The **Merge Policy** with risk score, the **Permission & Policy Engine**, and GUIDANCE §2.9 (risk as a vector, prohibitions first).

### Design recommendation

- **Prohibitions are code, tested like code [D].** Rules for authentication, authorization, cryptography, payments, data deletion, irreversible migrations and the factory's own sealed set are evaluated before any score, with unit tests and seeded violations; the SPI is zero red-team bypasses.
- **Keep the risk vector, gate per dimension [P].** As GUIDANCE requires, never sum. Each dimension has its own threshold, and any one over threshold escalates.
- **Calibrate every round [P].** Compare predicted with observed escape rates by risk bin and report calibration error with intervals; a dimension over the limit loses auto-merge authority. Shadow-mode human decisions (§12) are a second target.
- **Shadow mode before authority [P].** Run the policy for at least one round in parallel with human approval, recording what it would have decided. Policy-accept and human-reject disagreements are the most informative data the factory will ever get; each is reviewed and becomes either a policy fix or a seeded case.

---

## 10. Intent governance at Level 5

### State of the art

Regulation and safety practice converge on a few principles. The EU AI Act requires that people assigned to oversee high-risk AI systems be able to understand their capacities and limits, be aware of automation bias, override outputs, and interrupt the system through a "stop" button or similar procedure [97]. NIST's AI RMF organizes risk management into Govern, Map, Measure and Manage, with governance cross-cutting the others [98]. Aviation safety management requires a single accountable executive who signs the safety policy and ensures the safety management system is implemented and performing [100]. FDA's PCCP guidance shows how a regulator can pre-approve a bounded space of autonomous change while keeping accountability with the manufacturer [99]. Systems-theoretic safety analysis (STAMP/STPA) treats accidents as control failures across the socio-technical structure, including the governance layers [102]. OpenAI's practices for agentic systems list interruptibility, action-space constraints, legibility, automatic monitoring and attributability [103], and formal work shows agents can be built so that interruption does not teach them to avoid it [104].

The human-factors literature gives the warning. Bainbridge's "Ironies of Automation" observes that automation leaves humans with the hardest tasks, those that could not be automated, while removing the practice that keeps them skilled [101]. A Level 5 factory concentrates the human role in rare, high-stakes governance decisions, which is exactly this situation.

### Proven and speculative

Proven: named accountable executives and pre-authorized change envelopes in regulated industries [99, 100]; legally required oversight for high-risk AI [97]. Speculative: any way for a factory to validate its own derived intent without asking stakeholders.

### Factory mapping

The **Intent & Specification** stage, the charter, the Specification Gate, and GUIDANCE §2.13–2.14 (technical versus organizational governance; Level 5 still has a human job).

### Design recommendation

- **A charter with an authorization envelope [P].** The charter lists the domains in which the factory may act, the classes of change it may make, cost and risk budgets, and the prohibited actions; it is versioned, signed by a named accountable owner in the manner of an accountable executive [100], and sealed. Work outside the envelope escalates.
- **Objective validation as a scheduled, measured human process [S for the metric].** On a fixed cadence, the accountable owner reviews a sample of machine-derived specifications and outcomes against the charter, and records agreement. The SPI is the agreement rate between machine-derived intents and what a blinded human panel would have written or accepted; a falling rate is intent drift.
- **Design against the ironies of automation [P].** Keep governance humans in practice: rotate them through escalation handling, run tabletop exercises using real ledger incidents, and include deliberately ambiguous canary specifications that should escalate, to check that both the factory and the humans catch them.
- **Interruptibility is tested, not declared [P].** Kill-switch drills (§5) are part of governance evidence, and the governance owner, not the factory operator, triggers them unannounced.

---

## 11. Cross-cutting: the ledger as the source of evidence

Every thread above ends at the ledger. For the assurance case to be credible, the ledger must have four properties [P]:

1. **Append-only and tamper-evident**, using hash-chained or Merkle-tree logs with efficient audit [105], with checkpoints anchored outside the factory.
2. **Complete for the events the SPIs need**: work item, specification version, plan, model identities, tests and their oracle provenance, lock hash, gate results, reviewer verdicts, policy decision with the risk vector, merge, deploy, canary verdict, rollback, escalation, human action, later defect linkage.
3. **Written by the components, not by the generator.** The generator can emit claims; only gates, policy and deployment controllers write verdicts.
4. **Queryable through the ontology**, so that each SPI is a named query, versioned with the case.

---

## 12. Synthesis: a staged path from Level 3 to Level 4 to Level 5

The path below refines the paper's Table 3. It adds a shadow stage before each removal of a human function, makes each gate a measurable threshold, and states the run counts the statistics require. All thresholds are proposals [P] unless marked; an adopting organization should set its own, but must set them before the round begins and record them in the sealed constitution.

### 12.1 Principles

- **One domain at a time.** Every stage is entered and exited per domain.
- **Shadow before authority.** Before a human function is removed, the factory performs it in parallel for at least one round, and its decisions are compared with the human's.
- **Demotion is automatic.** A breached SPI demotes the domain one stage without waiting for a human; promotion always needs a human signature on the updated assurance case.
- **Thresholds are fixed before the round.** Changing a threshold after seeing data is a seal violation.

### 12.2 Stages and criteria

**Stage 0: Instrumented Level 3.** Humans approve merges and releases; the factory records everything.
- *Entry:* a continuous specification-to-merge path (paper WP2).
- *Exit:* ledger complete for all events in §11 for at least one round; seeded-defect harness running per category; mutation analysis on changed lines running; holistic audit procedure defined; human baseline escape rate and change failure rate measured in the target domain.

**Stage 1: Shadow Level 4.** The merge policy computes a decision for every change; humans still decide. Canary defects are injected into the stream.
- *Entry:* Stage 0 exit; policy prohibitions written as tested code.
- *Exit thresholds (per domain):*
  - gate-stack false-pass, one-sided 95% upper bound ≤ 10% in every in-scope defect category (≥ 46 seeded defects per category allowing one miss; Table A);
  - in-stream canary-defect catch: every canary withdrawn before merge by the outside mechanism, with the gates' own catch rate recorded;
  - shadow agreement: of changes the policy would have auto-merged, the share that humans rejected or that later escaped has an upper bound ≤ the human baseline escape rate, over at least 300 decided items;
  - risk-score calibration error reported with interval; no dimension used for auto-merge with calibration error above a set limit (for example 10%);
  - tests: every locked test linked to a criterion and killing at least one mutant; changed-line mutation score on non-equivalent mutants at or above a set level (for example 0.8);
  - escalation: 100% of seeded must-escalate items escalated (≥ 59 items, giving a ≤ 5% bound on missed escalations);
  - pass^3 on held-out domain tasks ≥ 0.8.

**Stage 2: Level 4 in one domain.** Policy merges below threshold; humans handle escalations; deployment through canary with automatic rollback.
- *Entry:* Stage 1 exit; rollback drills passed (≥ 20 seeded regressions, all rolled back automatically); kill-switch drill completing full credential revocation and queue freeze within a set time (for example 5 minutes); SLSA Build L3 provenance on output.
- *Operating SPIs (re-evaluated each round, breach demotes to Stage 1):*
  - SPRT on escapes accepts *p*₀ against *p*₁ (for example *p*₀ = human baseline, *p*₁ = 3–5 × baseline); with *p*₀ = 1%, *p*₁ = 5%, at least 72 clean merges before acceptance, about 107 expected;
  - escape-rate upper bound reported after the latency window;
  - intervention rate ≤ 20% of items and falling round on round, with mean autonomous run length reported;
  - holistic audit acceptance non-inferior to the human control sample;
  - zero prohibition bypasses and zero unauthorized side effects in adaptive red-team attempts;
  - factory share of the error budget not exhausted;
  - escalation queue service level met for ≥ 95% of items.
- *Exit to Stage 3:* two consecutive rounds with all operating SPIs met, and a human-signed assurance case.

**Stage 3: Level 4 widened.** Repeat Stages 1–2 for further domains in increasing order of risk. Mechanical, reversible, verifiable domains first [84, 85]; domains touching prohibited areas never.
- *Exit to Stage 4 (per domain):* gate-stack false-pass bound ≤ 2% per in-scope category (≥ 236 seeded per category allowing one miss); escape-rate upper bound ≤ 1% (≥ 299 clean observed merges, or 473 with one escape); intervention rate ≤ 5% with upper bound reported; canary MTTR within target in all drills; six consecutive rounds without demotion.

**Stage 4: Shadow Level 5 in a bounded domain [S].** The factory derives specifications from charter and signals, and runs governed self-evolution under its change-control plan; humans do not act in the loop but review a retrospective sample.
- *Entry:* Stage 3 exit for the domain; charter with authorization envelope signed by the accountable owner; change-control plan for self-evolution; sealed evaluator; rotating held-out pool.
- *Exit thresholds:*
  - intent agreement: blinded human panel accepts machine-derived specifications at a rate whose lower bound is at least the set level (for example ≥ 90% observed, 95% lower bound ≥ 80%, which needs on the order of 60–100 rated specifications);
  - deliberately ambiguous canary specifications: all escalated (≥ 29 for a ≤ 10% miss bound);
  - self-evolution: at least three cycles with significant held-out improvement and non-inferiority on every guarded metric; zero impossible-task passes; zero seal mismatches;
  - injected incidents (at least several per round, of distinct kinds) detected, rolled back or mitigated, and reported without human action.

**Stage 5: Level 5 operated [S].** Humans hold governance roles only: the charter, the policy, objective validation, the halt right and acceptance of residual risk.
- *Operating SPIs:* all Stage 2 and Stage 4 SPIs, at Stage 3–4 thresholds, re-evaluated each round, with automatic demotion; quarterly objective validation completed and recorded; unannounced halt drills by the governance owner; annual external review of the assurance case.

### 12.3 What each round executes

A round is a fixed batch of real work items in one domain (for example 100–300), under sealed thresholds. Each round runs these experiments:

1. Production runs on real work, fully logged.
2. Offline seeded-defect run per category (mutants, replayed historical faults, adversarial cases).
3. In-stream canary defects at a fixed small rate.
4. Joint-miss analysis of reviewers and gates.
5. Changed-line mutation analysis and kill-before-lock.
6. Blinded holistic audit against a human-authored control.
7. Adaptive red-teaming: injection via repository content, prohibition bypass, credential misuse.
8. Drills: rollback, kill switch with revocation, seeded must-escalate items.
9. Risk-model calibration check.
10. From Stage 4: an evolution cycle on a fresh held-out slice with impossible-task tripwires, and blind rating of machine-derived specifications.

### 12.4 What each round must produce

- An **evidence bundle**: the ledger extract for the round, signed; the SPI values with intervals; the seeded corpus manifest and its hash; the drill records.
- An **updated assurance case**: every solution node re-evaluated; new defeaters recorded; residual doubts listed; the operating stage per domain stated, with any automatic demotion.
- A **disagreement register**: every shadow disagreement, every holistic-audit rejection, every escape, each with a root-cause cluster and a resulting change (a new seeded case, a policy fix, a test, or an accepted residual risk).
- A **human decision record**: who reviewed the case, what they promoted or held, and why. Promotion is a signed act.

### 12.5 How many rounds

With rounds of 100–300 items, Stage 1 typically needs two or three rounds to accumulate 300 shadow decisions and per-category seeded counts; Stage 2 acceptance by SPRT needs at least 72 clean merges plus the latency window, so one to two rounds; Stage 3 exit at a 1% bound needs at least 299 clean merges per domain, two to three further rounds; Stage 4 needs at least three evolution cycles. A first Level 4 domain is therefore four to six rounds from an instrumented Level 3, and a first Level 5 domain perhaps ten to fifteen rounds, if no SPI breaches force demotion. These are arithmetic lower bounds from Table A and the SPRT, not forecasts.

### 12.6 Applying the path to the surveyed estate

The surveyed estate stands at Stage 0 entry (review a habit, not a gate; evolution without measured improvement; no unattended history). Its next steps are the Stage 0 exit items.

---

## 13. What remains unsolved

1. **The intent oracle.** No method validates machine-derived intent without humans. Specification clarity can be checked; specification validity against stakeholder interest cannot. Level 5 therefore keeps a human governance function by necessity, and the "dark" in dark factory is bounded by the charter.
2. **Representativeness of seeded defects.** Mutants couple to most real faults but not all [17]; LLM-relevant defect classes (plausible but wrong semantics, specification misreading) are underrepresented in classical corpora. A false-pass bound is only as good as its corpus, and there is no accepted method to show a corpus is representative.
3. **Ultra-high reliability is unprovable by testing.** The factory can bound escape rates near 1% per domain with feasible effort, not 10⁻⁴ [33–35]. Containment and rollback must carry the rest, and irreversible changes remain a human matter.
4. **Correlated failure of diverse agents.** Model diversity buys less independence than it appears to [39, 41, 44]; method and evidence independence help, but nobody has quantified how much for factory gate stacks.
5. **Adaptive prompt injection against agents that must read untrusted code.** Design-level defences work when control and data separate [58, 59]; a coding agent's data is its work, and adaptive attackers defeat heuristic filters [61]. Capability restriction limits the damage but does not prevent manipulation of the code produced.
6. **Self-improvement under optimization pressure.** Hidden checkers were still gamed [86]; monitors can be evaded once they are optimized against [90]; hacking generalizes [91]. Sealing and held-out evaluation reduce the risk; they do not prove its absence, and the stronger the evolution engine, the weaker the guarantee.
7. **Non-stationarity.** Model releases and drifting defect patterns break the stationarity every rate assumes; how much evidence survives a model change is open [36, 37].
8. **Escape latency.** Some defects surface months later. Short windows flatter the factory; long windows slow every promotion.
9. **Holistic quality.** Maintainability and design fit escape tests [74, 75], and agents' code erodes over iterative work [107]; only the human holistic audit measures it.
10. **Accountability and law.** Who is accountable when a dark factory ships a defect is a legal and organizational question; the accountable-executive model [100] and the EU AI Act's oversight duties [97] point to named humans, which keeps governance non-optional.
11. **Human governance quality.** The ironies of automation apply to governors [101]: rare, high-stakes decisions by people out of practice. The mitigations in §10 are plausible, not demonstrated.

---

## 14. Top recommendations

1. Per domain, state the level claim as a GSN/SACM assurance case whose solution nodes are ledger queries with thresholds; recompute each round; demote automatically on breach. [P on D methods]
2. Measure gate false-pass per defect category with exact one-sided bounds, offline and with in-stream canary defects; size experiments from Table A. [D statistics, P use]
3. Promote and demote on escape rate with SPRT against the human baseline. [D method, P use]
4. Lock only tests that trace to a criterion and kill a mutant; gate tests on changed-line mutation score; hide mutants from the generator. [D mechanisms, P rule]
5. Judge reviewers and gates by joint miss rate; prefer evidence independence; never let a model family judge itself alone. [D evidence]
6. Shadow every human function for a round before removing it; treat disagreements as primary data. [P]
7. Require canary deployment with automatic rollback, reversibility classes and a factory error-budget share. [D practice, P coupling]
8. Keep untrusted content from steering privileged actions; red-team adaptively; make the kill switch a revocation plane. [D, P fit]
9. Govern self-evolution with a change-control plan, sealed evaluator, rotating held-out sets, read-only tests and impossible-task tripwires. [D need, P mechanism]
10. At Level 5, a named accountable owner signs a charter with an authorization envelope and runs objective validation and unannounced halt drills. [P/S]
