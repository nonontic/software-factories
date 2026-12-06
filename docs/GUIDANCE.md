# Guidance: lessons from external review and from building this repository

This document distills an external technical review of the paper (December 2026) and what we learned while building the repository. It is written to be applied: each lesson is a rule, followed by the reason and how this repository now meets it. Use it when you revise the paper, extend the model, or build a factory from the specification in [`spec/`](../spec/README.md).

The review scored the work 8.3 out of 10. It rated the central thesis highest (9.5) and empirical validation lowest (6.5), and it recommended deepening rigor rather than redesigning. That shape sets the priorities below: keep the argument, strengthen the evidence.

## 1. What to keep

These ideas were judged original and should survive every revision unchanged in substance.

1. **A factory is a verification machine that happens to generate.** The hard problem is not producing code but establishing an independently checkable basis for trusting it. Removing a human reviewer without replacing the five functions they performed (spec conformance, intent conformance, defects outside the tests, constraint enforcement, accountability) creates an uncontrolled process, not autonomy.
2. **Autonomy is earned by evidence, not granted by architecture.** A level is a claim about operation, so it needs operational records.
3. **The weakest mandatory gate rule.** A factory operates at the minimum level of its mandatory stages. This is a conjunction, not an average.
4. **The factory's own architecture is machine-queryable.** A canonical model, an ontology, shape constraints and a property graph let the factory inspect and reason about itself.
5. **Self-evolution is a governance problem.** An optimizing system must not be able to redefine the criteria by which its success is judged (the sealed constitution and held-out evaluation).
6. **Intellectual restraint.** Say what is not demonstrated. The review counted this as a strength; keep it.

## 2. Rules learned

### 2.1 Report two numbers, never one

**Rule.** Report the *operational autonomy level* (an integer: the minimum over mandatory stages) separately from the *component maturity profile* (fractional scores per group). Never present an average as a level.

**Why.** The first version stated the weakest-gate rule in Section 3.3 and then led with an overall score of 2.9, which is an average. A reader cannot tell which number is the autonomy claim. The average overstates autonomy, which is the exact error the rule exists to prevent.

**Now.** `model/assessment.json` (schema version 2) carries `operational_autonomy` (integer level, the limiting stages and the rule used), `maturity_profile` (per group), `targets`, and an `evidence_confidence` grade for every score. The mean of the profile is still computed but is labelled as a maturity statistic, not a level.

### 2.2 A score without a rubric is an opinion

**Rule.** Publish the scoring rubric, the evidence each score rests on, how independent raters agreed, and which disagreements remain for a human to settle.

**Why.** Scores from survey agents are only as persuasive as the method that produced them. A reader must be able to repeat the scoring.

**Now.** [`model/RUBRIC.md`](../model/RUBRIC.md) defines integer stage levels, fractional group scores and four evidence grades (E0 claim, E1 built and tested, E2 exercised in a real run, E3 exercised repeatedly with rates). Three raters scored the same subject blind to each other, using different methods. Their agreement statistics and open disagreements are recorded in the assessment. Human adjudication is recorded per item in `model/adjudication.json`, with who decided and whether that person is independent of the subject. An item with no recorded decision stays pending; a decision is never implied. In this case the estate owner accepted the rater medians for all five disputed stages, and because the owner also built the estate, the record marks the adjudication as not independent.

### 2.3 Call the case study what it is

**Rule.** A single-operator estate, assessed by its builder over eleven weeks, is a *worked engineering assessment*, not empirical validation of the maturity model.

**Why.** There is one operator, a short window, the risk of confirmation bias, and no comparison baseline. Overclaiming here undermines the parts that are strong.

**Now.** The paper uses that term and lists the four limits explicitly. The headline finding is elevated instead: **components were mature while their integration was not.** A router that is not in the main loop, a coordinator never run on real work, an ontology agents rarely query, a review step that is not a gate, a registry that does not run its own proof commands. Having the parts is not having the system. This finding generalizes beyond the case.

### 2.4 Say what kind of thing each component is

**Rule.** Tag every component with its architectural nature: a deployable *service*, a *module* inside a service, an *artifact* with an integrity mechanism, a *policy*, or a logical *role*.

**Why.** Thirty-nine named components read like thirty-nine services. Most are not. The historical software factories failed partly because the factory cost too much to build; a reference architecture that implies heavy construction repeats that mistake.

**Now.** Each entry in `model/components.json` has a `nature` field. The paper, the graph and the site show it. A minimum viable factory is a handful of services; the rest are modules, artifacts and policies.

### 2.5 Show what the upper ontology buys

**Rule.** Justify BFO and the mid-level tier with competency questions that a flat domain schema would answer badly, and run those questions as tests.

**Why.** Triple counts and passing shape validation show that the ontology is consistent, not that it is useful. SHACL checks conformance to declared shapes, not the truth of the conceptual model.

**Now.** `ontology/competency/` holds three executable questions over a worked example. Each is run by `scripts/verify.sh`:
- a component (a continuant) versus an execution of it (an occurrent), so that "which runs of the gate failed last week" and "which gates exist" cannot be confused;
- an acceptance criterion (directive information) versus evidence that it was satisfied (descriptive information), so that a test result is never mistaken for the requirement;
- a traceability chain from a policy to the component it governs, the verification event that checked it, and the resulting evidence.

Together they form a small assurance case. That turns the ontology, the gates and the maturity model into one framework, which was the review's main forward suggestion.

### 2.6 A locked test is not a valid test

**Rule.** Treat test integrity (hash-locking), test validity (the test encodes the requirement) and requirement validity (the requirement encodes the intent) as three separate properties, each with its own control.

**Why.** The lock proves that a test was not changed after implementation began. It says nothing about whether the test was right, whether it covers edge cases, or whether the synthesizer misread the specification.

**Now.** The specification separates *oracle provenance* (where each test came from and which criterion it derives from), *specification clarity* (ambiguity) and *specification validity* (consistency, completeness, conflicts with other systems, grounding in the operational environment). Clarity is not validity: an unambiguous spec can still be wrong.

### 2.7 Name the kind of independence

**Rule.** When claiming independent review, say which kind: model diversity, context independence, method independence, or evidence independence.

**Why.** Reviewers from different model families still share training data, assumptions and blind spots. The strongest kind is evidence independence, where the reviewer checks against requirements and evidence established separately from the implementation, not another reading of the same code.

### 2.8 Measure false passes by category, with intervals

**Rule.** Report the false-pass rate per defect category (syntax, logic, boundary, concurrency, security, specification misreading, architectural), with the corpus composition and a confidence interval for each.

**Why.** A gate stack that catches 99% of injected syntax errors can miss most consequential defects. One aggregate rate hides that. Small samples need intervals: zero failures in 30 trials still allows a true rate near 10%.

**Now.** The sample code includes a seeded-defect harness that reports per-category rates with Wilson intervals, and the rule of three for zero-failure cases.

### 2.9 Risk is a vector, and some lines are not negotiable

**Rule.** Keep the risk dimensions separate (technical complexity, change impact, security exposure, business criticality, verification confidence, historical reliability) and put hard prohibitions in policy before any score is computed.

**Why.** A single scalar lets favourable dimensions offset an unacceptable one. A small change to an authentication boundary must not auto-merge because the generator has a good record.

**Now.** The sample code's merge policy evaluates prohibitions first and then a per-dimension threshold; it never sums across dimensions.

### 2.10 A kill switch must revoke, not just ask

**Rule.** The halt mechanism is an operational control plane with independently enforceable actions: terminate processes, revoke credentials, freeze merges and deployments, and roll back.

**Why.** Telling an agent to stop does not cancel a deployment already submitted to an external system or revoke a token already issued.

### 2.11 Write the threat model down

**Rule.** An architecture that claims unattended operation needs an explicit attack-surface model.

**What it must cover.**
- supply-chain compromise of model adapters, skills, tools and dependencies;
- compromise of the orchestrator itself;
- credential isolation;
- artifact provenance and signing;
- recovery from corrupted state or telemetry;
- privilege escalation across agents;
- prompt injection through repositories, documents, issues and dependencies.

### 2.12 Version everything, together

**Rule.** Specifications, contracts, tests, policies, code, ontology and deployed artifacts are versioned together, with immutable execution records linking them.

**Why.** When an API contract changes, the ontology, code graph, tests, documentation and downstream consumers must all move with it. A deployment must trace to the exact contract it was accepted against.

### 2.13 Separate technical from organizational governance

**Rule.** Keep the two kinds of governance apart and make each explicit.
- *Technical governance* covers gates, policies and the constitution.
- *Organizational governance* covers service ownership, architectural authority, data governance, regulatory accountability, separation of duties and change management.

**Why.** The first version folded both into one group. Multi-team estates and interacting factories need the second to be explicit.

### 2.14 Level 5 still has a human job

**Rule.** Level 5 requires ongoing *objective validation*: a human-owned process that checks that the factory's charter still matches the organization's interests, together with explicit authorization boundaries.

**Why.** A factory can operate exactly as designed and still produce outcomes nobody wants any more. That is a failure of intent governance, not of generation or verification.

### 2.15 Mark what is demonstrated

**Rule.** Every claim is labelled as *conceptual*, *normative* (a recommendation) or *demonstrated* (with a pointer to the evidence). Figures that show the full architecture mark which parts exist in the reference implementation.

**Why.** The architecture describes a Level 5 system; the implementation and the case demonstrate Level 2 to 3. Readers should not have to infer the difference.

## 3. Lessons from building the repository

These came from the work itself rather than the review.

- **One source of truth, everything generated.** The component model drives the graph, the ontology instances, the diagrams and the site. Twice, figures drifted from the schema when they were hand-drawn; regenerating from the model fixed both and added a sync check.
- **A verification gate that can be skipped is a suggestion.** `scripts/verify.sh` is the single entry point; the site build and the release both depend on it.
- **Privacy is a gate, not a habit.** A scrub check for private names runs before every push. Generalizing names into component roles also made the paper easier to read.
- **Keep a checkpoint before the context runs out.** Long autonomous sessions lose decisions at compaction unless state is written down first.

## 4. How the review's priorities map to this repository

| Priority | Review item | Where it is addressed |
|---|---|---|
| Critical | Operational level versus maturity average | §2.1; `model/assessment.json`; paper §3.3, §9 |
| Critical | Assessment method and evidence traceability | §2.2, §2.3; `model/RUBRIC.md`; paper §9.1 |
| High | Practical value of BFO | §2.5; `ontology/competency/`; paper §5 |
| High | Oracle quality and false-pass method | §2.6 to §2.8; sample code; paper §6 |
| High | Threat model, provenance, security boundaries | §2.10 to §2.12; paper §7; `spec/` |
| Medium | Responsibilities versus deployment boundaries | §2.4; `model/components.json`; paper §4 |
| Medium | Intent governance and specification validity | §2.6, §2.14; paper §3, §6 |
| Medium | Real-model, real-repository experiment | Designed in `spec/` as the evaluation protocol; not yet run |
