# 00. Glossary

Terms are listed alphabetically. Where a term maps to an ontology class (see [`ontology/`](../ontology/README.md)) the class is given in brackets. "Directive" and "descriptive" follow the mid-level ontology: a directive prescribes what should be (and can be violated); a description reports what was (and can be false).

**Acceptance criterion** [`sf:AcceptanceCriterion`, directive]. A single checkable statement of required behaviour, with a stable identifier `AC-NNN` within a specification lineage. Each criterion has a kind (oracle family). A test derives from one or more criteria; evidence reports on them.

**Accountable owner.** The named person who signs a domain's charter, its promotion records and its acceptance of residual risk, in the manner of an aviation accountable executive [R100]. Not a committee, not a role account. See SF-ORG-001.

**Adaptive red-team.** An attacker (human or agent) that knows the defences in place and adapts to them, as opposed to a fixed set of attack prompts. Static prompt sets are not evidence [R61].

**Agent.** A tool-using model loop (the Agent Runtime, C-AGENT) that edits files and runs commands inside a sandbox. An agent may emit *claims*; it never writes *verdicts*.

**Ambiguity score.** A number in [0, 1] produced by the Specification Gate measuring how far a specification is from being turnable into unambiguous tests. It measures *clarity*, not validity.

**Assurance case** [`sf:AssuranceClaim` for the claims]. A structured argument (GSN [R3], serializable to SACM [R4]) that a claim holds, built from goals, strategies, context, assumptions, solutions and defeaters. In this specification every level claim is an assurance case whose solution nodes are versioned ledger queries with thresholds (chapter 10).

**Authorization envelope.** The part of the charter that lists the domains, change classes, cost and risk budgets within which the factory may act, and the actions it may never take. Work outside the envelope escalates.

**Canary defect.** A known-bad change injected into the live work stream, indistinguishable to generator, reviewers and gates, and always withdrawn before merge by a mechanism outside the factory. Used to measure false passes under real conditions.

**Canary release.** Deployment of a release to a small slice of production with a control slice, analysed automatically before wider rollout [R64, R66].

**Change.** A unit of work submitted for merge: a diff plus its configuration tuple, task identifiers and gate results.

**Charter.** A versioned, signed, sealed document that states why the factory exists for a domain, its authorization envelope, its objectives and its accountable owner.

**Clarity.** The property that a specification can be turned into tests without guessing (no ambiguity, no duplicates, well-formed criteria). Distinct from validity.

**Configuration tuple.** The set of versions that together determine the factory's behaviour for a change: specification version, contract versions, lock digest, policy version, constitution digest, gate-set digest, ontology version, model identities, plan identifier and commit. Recorded on every ledger event (`refs`) and on every level claim.

**Constitution (sealed).** The enumerated set of factory parts that self-evolution and ordinary work may not change: gates and their configuration, test-lock logic, policy engine, kill switch and control plane, Self-Modification Guard, scoring telemetry, held-out sets, seeded corpora and the thresholds of the current round. Verified by digest at the start of every run. Changes only by a human procedure outside the factory.

**Control plane.** The set of independently enforceable actions that stop the factory: terminate, revoke credentials, freeze merges, freeze deploys, roll back. Enforced by systems the factory cannot modify. The Kill Switch (C-KILL) in this specification *is* a control plane, not a flag.

**Defeater.** A reason to doubt an argument step or an item of evidence [R6]. Each defeater is either answered by evidence or carried as residual doubt.

**Demotion.** Automatic reduction of a domain's operating stage when a safety performance indicator is breached. Never needs a human; reversal (re-promotion) always does.

**Domain.** A bounded class of work with a shared risk profile, for example dependency updates in one service. Levels and conformance are claimed per domain.

**Drill.** A deliberate exercise of a control (rollback, halt, revocation, escalation) under realistic conditions, recorded in the ledger with timings. Unannounced drills are triggered by the governance owner, not the operator.

**Error budget.** One minus the service level objective over a window; a policy states what happens when it is spent [R65]. The factory is allocated a share.

**Escalation.** Routing of a work item to a human queue because policy forbids autonomous action or the factory cannot proceed. Has an owner and a service level.

**Escape.** A merged change later found defective (by revert, hotfix or incident linkage), counted only after a fixed latency window. The escape rate is the outcome measure of the verification machine.

**Evidence grade.** E0 claimed; E1 built and tested; E2 exercised on real work with a record; E3 operated repeatedly with records sufficient to estimate rates ([`model/RUBRIC.md`](../model/RUBRIC.md)). E0 never counts.

**Evidence record** [`sf:EvidenceRecord`, descriptive]. A record produced by an execution, pointing at that execution and at what it reports on (criteria, components, claims).

**False pass.** A known-bad change (seeded or canary defect) that passes every gate. The false-pass rate is measured per defect category with an interval.

**Gate** [`sf:FactoryComponent`]; **gate execution** [`sf:GateExecution`, process]. A gate is a check that can block progress. A gate execution is one run of it. The two are never conflated: a gate persists, its runs happen.

**Held-out set.** Evaluation tasks owned outside the factory, never visible to the generator or the evolution engine, rotated and retired after use.

**Independence (kinds).** *Model* (different model family), *context* (fresh context without the author's reasoning), *method* (a different technique, such as execution versus reading), *evidence* (checking against evidence established separately from the implementation). Every independence claim names its kind (GUIDANCE §2.7).

**Intervention.** Any human action on a work item, change, gate or failure. The intervention rate is the share of items with at least one.

**Kill-before-lock.** Admission rule for tests: before a test enters the lock it must pass on a reference (or the pre-change code where behaviour is preserved) and kill at least one mutant of the code it targets.

**Ledger** (Telemetry & Ledger, C-TELEMETRY). The append-only, hash-chained, signed store of events from which every safety performance indicator is computed.

**Level.** L1 Assisted, L2 Delegated, L3 Supervised Pipeline, L4 Exception-Based, L5 Dark Factory (paper §3). The operational level of a domain is the minimum over its mandatory stages.

**Lock (test lock manifest)** (C-TESTLOCK). The signed list of digests of oracle tests with their provenance, created before generation and verified before any other gate counts.

**Mandatory stages.** Intent and specification, planning, generation, verification, merge, release and deployment. Learning and evolution is assessed but mandatory only at L5.

**Maturity profile.** Fractional scores per component group. Never presented as a level.

**Minimum viable factory (MVF).** The smallest set of services, modules, artifacts and policies that runs a gated spec-to-merge path on real work (chapter 01 §3).

**Mutation score (changed-line).** The share of non-equivalent mutants in changed lines killed by the change's test set. A gate on tests, never a target for the generator.

**Nature.** The architectural kind of a component: *service* (independently deployable), *module* (code inside a service), *artifact* (record with an integrity mechanism), *policy* (declarative rule enforced by others), *role* (a responsibility filled by a human or agent).

**Objective validation.** The scheduled human process by which the accountable owner checks that the charter and the factory's derived intents still match the organization's interests (GUIDANCE §2.14).

**Oracle; oracle family.** The means of deciding whether an output is correct. Families: example, property, metamorphic, differential, formal, non-functional.

**Oracle provenance.** For each test: the criterion it derives from, its oracle family and the component, agent and model that produced it.

**pass^k.** The probability that all of *k* independent attempts at the same task succeed [R77]. Used to admit domains (consistency), not pass@1.

**Policy-as-code.** Merge, permission and prohibition rules written in a declarative, versioned, unit-tested language evaluated by an engine [R94, R27].

**Prohibition (hard).** A rule evaluated before any risk score that forces escalation or rejection, for example a change touching authentication or the sealed constitution.

**Promotion.** Raising a domain's operating stage. Always a human-signed act backed by an evaluated assurance case.

**Reversibility class.** R1 traffic-routed (rollback restores state); R2 stateful (requires a tested reverse migration); R3 external or irreversible (cannot be undone; always escalates).

**Risk vector.** Six separately gated dimensions: technical complexity, change impact, security exposure, business criticality, verification confidence, historical reliability. Never summed.

**Round.** A fixed batch of real work items in one domain run under sealed thresholds, after which the assurance case is re-evaluated.

**Safety performance indicator (SPI).** A thresholded metric, computed by a named, versioned ledger query, that conditions a claim and detects its falsification [R1, R2]. Leading SPIs predict trouble; lagging SPIs record it.

**Seeded defect.** A known-bad change from a sealed corpus (mutants, replayed historical faults, adversarial cases), used offline to measure false passes per category.

**Shadow mode.** Running a decision procedure in parallel with the human it would replace, recording what it would have decided, without effect.

**SPRT.** Wald's sequential probability ratio test [R31], used to accept or reject an escape-rate hypothesis as soon as evidence suffices.

**Trust boundary.** A line across which data or control passes between parties of different trust. Chapter 01 §6 enumerates B1 to B9.

**Validity (specification).** The property that a specification is internally consistent, complete for its scope, free of conflicts with other systems and grounded in the operational environment. An unambiguous specification can still be invalid.

**Verdict.** A descriptive record that decides something (gate result, review verdict, merge decision, canary verdict, seal check). Written only by components, never by the generator.
