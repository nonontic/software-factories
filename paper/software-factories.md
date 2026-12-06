# Software Factories: A Verification Machine That Happens to Generate

A reference architecture, a maturity model and a worked assessment for autonomous software production

## Abstract

Large language model agents can now write, test and repair code at a pace that makes the human reviewer the slowest component in the delivery chain, and the industry has begun to talk about "dark factories" with no human in the loop. This paper argues that the phrase describes the wrong thing. A dark software factory is a verification machine that happens to generate. Its throughput is bounded by its oracle and its merge policy, not by its models, and its autonomy is earned by measured evidence, never granted by architecture.

We place the idea in its history; define a five-level maturity model with a "weakest mandatory gate" rule that keeps the integer operational level apart from a fractional maturity profile; present a reference architecture of 39 components, each typed as a service, module, artifact, policy or role; and give a four-tier ontology whose competency questions compose into an assurance case. We treat verification, a safety envelope with an explicit threat model, and governed self-evolution as the load-bearing parts. A worked engineering assessment of one estate by three blind raters places it at operational Level 2 with a maturity mean of 2.93, and finds its components mature and their integration not. We close with a staged, statistically sized path towards Levels 4 and 5, a reference implementation whose 131 tests pass, and what remains unsolved.

## 1 Introduction and thesis

Between 2023 and 2026 the cost of producing a plausible change to a codebase fell by roughly two orders of magnitude, while the cost of establishing that the change is correct, safe and wanted fell hardly at all. Every engineering organization that has adopted coding agents has met the consequence. The pull request queue grows faster than reviewers can read it. Review becomes cursory, then ceremonial. Some teams add reviewers, which restores the old bottleneck at higher cost. Others remove the reviewer and call the result a factory.

The second response is usually taken without asking what the reviewer was doing. A reviewer performs at least five functions: checking that the change meets the specification, that the specification is what the requester wanted, that the change breaks nothing the tests do not cover, and that it violates no security, legal or architectural constraint, and bearing accountability for the outcome. A factory that removes the human without replacing each function with a mechanism has not become autonomous; it has become unsupervised, which is a different and worse condition.

The position of this paper can be stated in three sentences.

**A dark software factory is a verification machine that happens to generate.** The generator, whether a frontier model, a swarm of them or a deterministic emitter, is the cheap and replaceable part. What makes a factory a factory is the apparatus that decides whether an output is acceptable: the specification, the tests that operationalize it, the gates that run them, the reviewers that look for what the tests miss, the policy that decides what merges without a person, and the telemetry that shows whether those decisions were right.

**Autonomy is earned by evidence, not granted by architecture.** A box labelled "autonomous merge" does not make a factory Level 4. Architecture determines what level is attainable; only operating history, with measured intervention, escape and false-pass rates, determines what level has been attained.

**The bottleneck is the oracle and the merge gate, not the model.** If the oracle is weak, a better model produces wrong code faster. If the merge gate requires a human, throughput is that human's throughput however many agents run upstream.

**Claims and evidence.** We label claims so that a reader need not infer their status. *Conceptual* claims are arguments and definitions: the thesis, the five levels, the weakest mandatory gate rule, the reviewer's five functions. *Normative* claims are recommendations: the reference architecture, the threat model, the work packages and every threshold in Section 10, which are proposals. *Demonstrated* claims rest on artifacts in the accompanying repository that a reader can run: the canonical component model and everything generated from it (`model/components.json`), the ontology validation and competency questions (`ontology/`, `ontology/competency/`), the rubric and three-rater assessment (`model/RUBRIC.md`, `model/assessment.json`), and the reference implementation and its tests (`sample/`), all behind one entry point, `scripts/verify.sh`. The architecture describes a Level 5 system; what is demonstrated is a Level 2 estate and a teaching implementation of the control structure for all five levels. Nothing here demonstrates a factory operating at Level 4.

## 2 Background

### 2.1 The first software factories

The phrase "software factory" is older than the personal computer. Hitachi Software Works opened in 1969 to bring manufacturing discipline to program production; Toshiba, NEC and Fujitsu followed, and System Development Corporation tried a version in the United States. Cusumano's study remains the best empirical account [1], and its central finding is often misread. The Japanese factories were not distinguished by automation. They were distinguished by process standardization, reuse, systematic measurement of productivity and defects, and a culture that treated software production as repeatable rather than a craft. Their tools were modest. Their discipline was not.

### 2.2 Software Factories, product lines and model-driven development

Greenfield and Short revived the term in 2004 [2], proposing a "software factory schema" of viewpoints, domain-specific languages, patterns, frameworks and tools from which members of a product family could be assembled from models. The idea sits within the software product line tradition [3] and model-driven engineering, and rested on a bet that generators would make much application code derivable. The bet paid off in narrow domains and not in general, for an instructive reason: building the factory cost more than most product families could amortize, and the models proved as hard to get right as the code.

### 2.3 Lights-out manufacturing and the analogy it supports

A "lights-out" plant runs without human presence for extended periods; FANUC's robot-building facility is the canonical example. Two lessons carry over. Lights-out operation is reached last, and only for parts families whose process is stable and whose inspection is automated. And inspection precedes autonomy: gauging, statistical process control and automated rejection are installed first, and the people leave afterwards. What does not carry over is the stability of the product. A line makes the same part for years; a software factory makes something new each time, so its inspection must be derived from each specification. That is why the oracle problem of Section 6 is harder for software than for steel.

### 2.4 Driving automation as a template for levels

The SAE J3016 taxonomy of driving automation is the most successful maturity scale for autonomy outside software [4]. We copy three of its choices. Levels are defined by who is responsible for the task and for fallback, not by technical sophistication. Levels are scoped to an operational design domain, so a vehicle can be Level 4 in one area and Level 2 elsewhere. And a higher level is not a better product; the target level is a business decision rather than an aspiration.

### 2.5 Coding agents, 2023 to 2026

Between 2023 and 2026 coding systems moved from completion to chat to agents that edit files and run commands in a loop. Scores on SWE-bench [5] and its human-validated Verified subset [6] rose from low single digits to a majority within about two years, though contamination and weak tests make absolute numbers hard to interpret [7]. The length of task agents complete at 50% reliability has doubled roughly every seven months, but the 80% horizon is several times shorter, and the gap is not closing [8]. Grading also overstates usefulness: when maintainers reviewed agent patches a benchmark grader had passed, roughly half would not have been merged [9]. Studies of agent-authored pull requests show generation is plentiful, acceptance is scarce, and acceptance depends heavily on the strength of the repository's own tests [10].

## 3 A five-level maturity model

### 3.1 Definitions

Each level is defined by the human's role, the SAE choice, so that levels can be told apart by observation.

**Level 1, Assisted.** The human is the author. AI suggests code through completion or chat, and the human writes, reviews, tests and ships every change.

**Level 2, Delegated.** The human is the reviewer. Agents execute bounded tasks end to end inside a workspace and propose a change; a human reviews and merges every change. Most organizations using coding agents operate here.

**Level 3, Supervised Pipeline.** The human is the approver. A spec-to-ship pipeline with machine gates runs multi-step work, and humans approve at defined gates, typically specification, merge and release. The pipeline does the checking; the person confirms.

**Level 4, Exception-Based.** The human is the exception handler. The factory runs unattended under policy; humans set intent, own the policy that decides what may merge and ship, and handle escalations. The common case involves no human and the rare case reliably reaches one.

**Level 5, Dark Factory.** No human is in the production loop, from intake through deployment, operation and self-improvement. Humans sign the charter, validate that it still matches the organization's interests, and retain the ability to halt (Section 3.6). Their roles are governance roles, not production roles.

### 3.2 Evidence rules

A claim to a level is a claim about operation, so it needs operational evidence. Level 2 requires records of bounded agent tasks in an isolated workspace whose changes were reviewed and merged. Level 3 requires a pipeline with at least specification, generation, verification and merge stages that has run multi-step work and whose gates have rejected defective changes, which shows they discriminate. Level 4 requires an unattended run history long enough to estimate intervention, completion and escape rates, and an escalation path that routes failures to humans as a queue with a service level. Level 5 requires the same for the whole chain including deployment and rollback, self-modification bounded by controls the factory cannot alter, and the governance conditions of Section 3.6.

### 3.3 The weakest mandatory gate rule

**A factory is at most the level of its most human-bound required stage.** If every change must pass an interactive human approval before merging, the factory is at most Level 3, however autonomous the stages around that approval. The rule is a conjunction, not an average: the level of a pipeline is the minimum over its mandatory stages.

Two consequences are easy to miss. Averaging stage scores systematically overstates autonomy: five stages at Level 4 and one at Level 2 average 3.7, but any change that traverses all six operates at Level 2. And raising any stage that is not the minimum yields nothing at the level of the whole. Section 9 shows a real estate in exactly this position: a maturity mean of 2.93 and an operational level of 2.

### 3.4 Stages against levels

Table 1 gives the human role at each pipeline stage, per level. To place a factory, find for each mandatory stage the column that matches its operation; the lowest such column is the factory's level.

| Stage | L1 Assisted | L2 Delegated | L3 Supervised Pipeline | L4 Exception-Based | L5 Dark Factory |
|---|---|---|---|---|---|
| Intent and specification | Human writes | Human writes | Human writes, machine checks ambiguity | Machine drafts, human signs off exceptions | Machine derives from charter and signals |
| Planning | Human | Human or agent, human accepts | Machine plans, human approves | Machine plans under budget | Machine plans and re-plans |
| Generation | Human, AI suggests | Agent in workspace | Agent swarm under orchestrator | Agent swarm, routed by evidence | Same, plus generator selection by outcome |
| Verification | Human | Human plus ad hoc tests | Machine gates, human reads results | Machine gates plus mandatory independent review | Same, with ground-truth evaluation and gate audit |
| Merge | Human | Human reviews and merges | Human approves | Policy with risk vector; human on escalation | Policy only |
| Release and deployment | Human | Human | Human approves | Canary and automatic rollback; human on escalation | Automatic, operated |
| Learning and evolution | None | Human edits prompts | Human curates from telemetry | Proposals from telemetry, human accepts | Governed self-evolution, human can halt |

*Table 1. Human role by stage and level.*

Figure 1 shows the levels as a ladder, and Figure 11 how human involvement falls across stages. Generation is automated first and specification last, because specification is where intent enters, and intent is what a factory cannot manufacture for itself.

![Figure 1. The five autonomy levels and the human role at each.](../diagrams/out/01_levels_ladder.svg)

![Figure 11. Human involvement by pipeline stage across the five levels.](../diagrams/out/11_human_involvement.svg)

### 3.5 Two numbers: operational level and maturity profile

The rule implies that maturity is reported as two numbers that are never merged. The *operational autonomy level* is an integer: for each mandatory stage, the column of Table 1 matching its normal operation, supported by evidence of grade E2 or better; then the minimum, with the limiting stages named. The *component maturity profile* is one fractional score per group: the highest level the group fully meets in operation, plus the fraction of the next level's capabilities that exist and pass their own tests, capped at 0.9. The fraction rewards building; the integer requires operating. A capability not wired into the normal path does not raise a stage. The profile's mean is a maturity statistic, never a level.

Every score carries an *evidence confidence*. The rubric (`model/RUBRIC.md`) grades evidence E0, claimed in documentation only, which never counts; E1, built and passing its own tests; E2, exercised on real work at least once, with a record; and E3, operated repeatedly, with records enough to estimate rates. Confidence is low, medium or high as the best support is E1, E2 or E3. A Level 4 claim needs E3 by definition, because it is a claim about rates.

### 3.6 Specification validity and intent governance

Two properties of a specification are easily conflated. *Clarity* is the absence of ambiguity: one can tell what would satisfy it. *Validity* is whether it is the right thing to want: internally consistent, complete for the cases that matter, compatible with the systems it touches, and grounded in the environment where the software will run. A Specification Gate can score clarity and catch some invalidity, such as contradictory criteria. It cannot establish validity in general, and an unambiguous specification can be wrong; every downstream gate will then faithfully verify the wrong thing.

At the scale of the factory, validity becomes intent governance. A factory can operate exactly as designed and still produce outcomes nobody wants any more, because the organization's interests have moved and the charter has not. Neither generation nor verification can detect this. Level 5 therefore requires three things outside the production loop: *objective validation*, a scheduled, human-owned process that samples what the factory derived and shipped, checks it against the charter and current interests, and records the agreement rate; *authorization boundaries*, a charter enumerating the domains, change classes, budgets and prohibited actions within which the factory may act; and a *named accountable owner* who signs the charter, as AI regulation already requires for human oversight of high-risk systems [11] and as risk-management frameworks place governance across every function [12]. Level 5 removes humans from production, not from governance.

## 4 Reference architecture

### 4.1 Nine groups, 39 components

The reference architecture decomposes a factory into nine groups and 39 components, listed in Table 2 with each component's architectural nature (Section 4.2). Every figure, ontology individual and graph node in this work is generated from one model (`model/components.json`), so counts cannot drift. Each group answers one question the factory must be able to answer.

| Group | Question | Components (nature) |
|---|---|---|
| Intent & Specification | What is wanted, precisely? | Intent Intake (module); Specification Gate (module); Contract & Schema Registry (artifact) |
| Planning & Orchestration | In what order, by whom, at what cost? | Planner (module); Swarm Orchestrator (service); Model Router (module); Budget Governor (module) |
| Generation | Who writes it? | Agent Runtime (service); Model Provider Adapter (module); Skill Library (artifact); Deterministic Generators (module) |
| Verification & Assurance | Is it right? | Test Synthesizer (module); Test Lock Manifest (artifact); Layered Verification Gates (module); Static & Security Analysis (module); Independent Review Agents (role); Evaluation Harness (module) |
| Isolation & Safety | What is the worst case, and can it be stopped? | Execution Sandbox (service); Kill Switch (policy); Self-Modification Guard (policy); Permission & Policy Engine (policy) |
| Integration & Release | How does verified work reach users? | Worktree Merger (module); CI Runners (service); Release Packager (module); Documentation Sync (module); Deployment & Operations (module) |
| Knowledge & Memory | What does the factory know? | Ontology Stack (artifact); Knowledge Graph (service); Code Graph Index (module); Session Memory & Handoff (artifact) |
| Governance & Evolution | What is the factory, and how does it change? | Standards & Tenets (policy); Capability Registry (artifact); Telemetry & Ledger (artifact); Self-Evolution Engine (module); Assimilation Pipeline (module) |
| Execution Substrate | Where does it run? | Developer Workstation (role); Remote Build Node (service); Ephemeral VM Runners (service); Model Hosts (service) |

*Table 2. Component groups, the question each answers, and components with their architectural nature.*

Two glosses matter later. The Model Provider Adapter includes a deterministic mock, so the factory can be tested without a model. CI Runners replay the gates on every change, because a gate that runs only on the author's machine is a claim, not a check.

### 4.2 What kind of thing each component is

Thirty-nine named components read like thirty-nine services, and that reading would repeat the mistake of Section 2.2: a factory that costs more to build than its products can amortize. A *service* is independently deployable with its own lifecycle; a *module* is code inside a service or library; an *artifact* is a record with an integrity mechanism, such as a lock manifest or ledger; a *policy* is a declarative rule enforced by other components; a *role* is a responsibility a human or agent fills. The model has 8 services, 18 modules, 7 artifacts, 4 policies and 2 roles. A minimum viable factory is therefore a handful of services, an orchestrator, an agent runtime, a sandbox, a CI runner and a model host, with most of the verification group living inside them. Figure 2 shows the full architecture, which is normative; the reference implementation of Section 11 realizes 13 of its 39 components in teaching form.

### 4.3 The spec-to-ship data flow

Figure 2 shows the groups and their dependencies, and Figure 3 the main flow of work, the spec-to-ship pipeline.

![Figure 2. Reference architecture: nine groups and 39 components.](../diagrams/out/02_reference_architecture.svg)

Work enters through Intent Intake. The Specification Gate either rejects it or feeds the Contract & Schema Registry, the Planner and the Test Synthesizer. The last feed is the architecturally significant one: tests are synthesized from the specification, not the implementation, and hashed into the lock before any generator runs, so the oracle exists, frozen, before the thing it judges. The Planner emits a task DAG; the Swarm Orchestrator dispatches tasks to Agent Runtimes under the Model Router and Budget Governor. Each agent runs inside the Execution Sandbox under the Permission & Policy Engine, and when it finishes it does not merge; it submits to the Layered Verification Gates, which check the lock, run static analysis and the evaluation harness, and enforce the standards. Gate-passing output reaches the Worktree Merger and Independent Review Agents, then CI Runners, the Release Packager and Deployment & Operations. Telemetry feeds the Self-Evolution Engine, which updates skills, standards and ontology under the Self-Modification Guard. That closing loop distinguishes a factory from a pipeline: its output includes changes to itself.

![Figure 3. The spec-to-ship pipeline from intent intake to deployment and telemetry.](../diagrams/out/03_spec_to_ship_pipeline.svg)

The flow implies a requirement the figure does not show: everything that takes part in an acceptance decision is versioned together. Every execution record names the exact tuple it ran against: specification and contract versions, lock-manifest hash, policy version, model identities, source commit, ontology version and artifact digest. When a contract changes, tests, code graph, documentation and consumers move with it, and a deployment traces to the contract it was accepted against. Without the tuple an escape cannot be attributed, a rollback cannot be validated, and a level claim cannot be re-checked. Section 7 adds signing so the tuple can be trusted.

### 4.4 Structural properties of the architecture graph

Because the architecture is stored as a graph (Section 5), structural questions can be answered by query, and Figure 4 shows the component graph. Verification is a hub: every route from generation to integration passes through the Layered Verification Gates, and a query detects any path to merge that bypasses them (Section 5.7). But a graph shows which edges should exist, not which are exercised. The estate of Section 9 had edges in its model that never ran, and only run records reveal that.

![Figure 4. Component graph: the 39 components and their typed relationships.](../diagrams/out/04_component_graph.svg)

### 4.5 Technical and organizational governance

The Governance & Evolution group, with the policies of Isolation & Safety, holds *technical governance*: the standards gates enforce, the policy engine, the capability registry, the ledger and the sealed constitution of Section 7.5. It does not hold *organizational governance*: service ownership, architectural authority over interfaces, data governance, regulatory accountability, separation of duties and change management. Those are decisions by people with standing in the organization, which the factory consumes as inputs: an ownership map that routes escalations, a rule forbidding the factory from approving changes to its own policy, a list of contracts whose change needs architectural sign-off. In a single-team estate the two collapse into one person. Across teams, or across factories consuming one another's contracts, the difference is between a factory that knows whom to ask and one that merges a breaking interface change because no policy said not to.

## 5 The knowledge layer: a four-tier ontology

### 5.1 Why a factory needs an ontology

A factory needs a vocabulary more precise than naming conventions. Without one, a "test" is a file to the planner, a run to the gate and a requirement to the reviewer. Humans resolve such ambiguity in conversation; between machines it causes silent defects. An ontology fixes the meaning of terms, makes their relationships explicit, and permits automated checking.

### 5.2 Four tiers

The stack has four tiers, shown in Figure 5, each answering a different question and changing at a different rate.

**Tier 1, upper.** A subset of Basic Formal Ontology (BFO), the ISO/IEC 21838-2 top-level ontology [13], using the official identifiers so that anything above it stays interoperable. BFO distinguishes continuants, which persist (objects, qualities, information on a medium), from occurrents, which unfold in time (processes). Its value is discipline: every domain class must say what kind of thing it is. A component is a continuant; a pipeline run is an occurrent; a specification is information copyable between carriers, a generically dependent continuant.

**Tier 2, mid-level.** The vocabulary domains share and BFO omits, in the style of the Common Core Ontologies [14]. Its centre is the information content entity, split into directive content, which prescribes (specifications, policies, acceptance criteria), and descriptive content, which reports (test results, telemetry, ledgers). A directive can be violated and a description can be false, and a factory must know which kind of claim it is checking.

**Tier 3, domain.** The factory itself: a class per group and per component, the five levels, and properties such as feeds, produces, consumes and governed by. It is generated from the canonical model, and each of its 62 classes is checked to reach a BFO class through subclass edges.

**Tier 4, graph binding.** Annotations naming the graph label each class takes, the relationship type each property becomes and the key that identifies instances, so that the class a reasoner sees is the label a query selects.

![Figure 5. The four-tier ontology: upper (BFO), mid-level, domain, graph binding.](../diagrams/out/05_ontology_four_tier.svg)

### 5.3 Validation and its limits

SHACL shapes [15] constrain the instances: every component in exactly one group, every relationship typed with typed endpoints. The validation script checks conformance and that every tier-3 class reaches BFO, in seconds, on every change. This establishes less than it appears to. Shape validation shows conformance to declared shapes, not the truth of the conceptual model, and a consistent ontology need not be a useful one. Usefulness must be shown by questions it answers that a simpler schema answers badly.

### 5.4 Graph binding and schema

The schema derived from tier 4 is plain Cypher DDL [16]: nodes with uniqueness constraints, typed edges, and a group label on each component so queries select by label rather than join. Loaded into Neo4j 5, the model yields 53 nodes and 95 relationships, and all ten shipped example queries run. Figure 10 shows the schema.

![Figure 10. The property-graph schema: node labels, relationship types and constraints.](../diagrams/out/10_graph_schema.svg)

### 5.5 Competency questions: what the upper tiers buy

We state three questions that a flat schema answers badly as executable tests over a worked example (`ontology/competency/`); the verification script fails on any mismatch with the expected answers.

*Components versus executions.* Which gates exist, and which gate executions failed in March? A flat gate table with a status column returns a gate once per run, stores "failed" on the gate so that it is both passing and failing, and loses gates that never ran. The continuant–occurrent split keeps the gate apart from each run, and the tier-1 disjointness axiom lets a query assert that nothing is both.

*Directive versus descriptive.* Which acceptance criteria lack evidence of a pass? A requirements table with criterion, expected and result columns cannot tell what should happen from what did. In the example, a test declares an expected "pass" for a criterion but never ran, and a naive query reports the criterion covered. Because tests are directive and evidence descriptive, the competency query demands a descriptive record produced by an execution, and returns the two criteria not in fact supported.

*Traceability.* Show the chain from a policy to the component it governs, the execution that verified it, the evidence produced and the claim supported, and find broken chains. If evidence is a row with a free-text source, an orphan screenshot supports a claim as well as a real run. Typed relations make each hop checkable, and the query returns the claim with no execution behind its evidence.

The questions are deliberately mundane. They are the confusions that, between machines, produce a dashboard reporting a requirement as met because a test for it exists.

### 5.6 One framework: the assurance case

The competency questions compose into an assurance case, and that ties the ontology, the gates and the maturity model into one framework. An assurance case is a structured argument that a system meets a claim, each leaf discharged by evidence; the Goal Structuring Notation gives it a standard form [17], and UL 4600 applies it to autonomous products, conditioning claims on thresholded performance indicators that detect when a claim is falsified in operation [18].

Figure 13 shows the shape. The top goal is "the factory operates at Level N for domain D", in the context of a sealed charter, a policy with prohibitions, and the rubric's thresholds. The strategy is the weakest-gate rule: argue each mandatory stage, so that the weakest bounds the claim. For verification the sub-argument covers integrity, validity, independence and a false-pass bound, and each solution is a ledger query: the lock manifest, oracle provenance, mutation score, the per-category false-pass bound, the review record. The ontology supplies the types that make the queries mean what they say; the gates produce the evidence; the maturity model supplies the claim and thresholds. Because every solution is a query, the case is re-evaluated each round, and a breached threshold falsifies the claim mechanically. An argument can look complete and be wrong, so each inference also carries its defeaters, such as "the seeded corpus is unrepresentative", with confirmation bias treated as a central hazard [19]. Figure 13 leaves rater agreement as an undeveloped assumption, the honest state of Section 9.

![Figure 13. Assurance case for a level claim in Goal Structuring Notation: every mandatory stage is argued, and the weakest stage bounds the claim.](../diagrams/out/13_assurance_case.svg)

### 5.7 How a factory queries it

Questions about the factory become queries. One finds components with no path to verification:

```cypher
MATCH (c:Component)
WHERE NOT c:VerificationAssurance
  AND NOT EXISTS { MATCH (c)-[*1..6]->(v:VerificationAssurance) }
RETURN c.id AS id, c.name AS component
ORDER BY id;
```

Others find the shortest path from intake to deployment, the minimum set of gates to audit, and the Kill Switch's blast radius, to be retested when the halt mechanism changes. At run time the same graph serves agents: which contracts a task consumes, which standards a gate enforces, which components a self-evolution proposal touches. The assessment found this loop missing in practice.

## 6 Verification as the core

### 6.1 The oracle problem

Testing distinguishes how to run a test from how to know the correct answer; the second is the oracle problem [20]. In conventional development the oracle is the specification plus the developer's and reviewer's judgment, mostly tacit. A factory must make it explicit, because the entity that applied tacit judgment has been removed. An agent that writes both the implementation and its tests has a trivial oracle: it can make them agree by construction. The central engineering problem of a dark factory is building oracles independent of the generator, specific to the change, and strong enough to catch the failures that matter.

### 6.2 The test lock

The simplest mechanism that closes the commonest loophole is the Test Lock Manifest. After tests are synthesized, the lock records a content hash of each; before any other verification counts, the gates recompute them. A generator that deletes a failing test, relaxes an assertion or substitutes a vacuous file changes a hash and is rejected. From the reference implementation:

```python
class TestLock:
    @classmethod
    def lock(cls, files: dict[str, str]) -> "TestLock":
        return cls({name: sha256(body) for name, body in files.items()})

    def verify(self, files: dict[str, str]) -> list[str]:
        """Return violations: locked tests that are missing or changed."""
        bad = []
        for name, digest in self.hashes.items():
            if name not in files:
                bad.append(f"{name}: missing")
            elif sha256(files[name]) != digest:
                bad.append(f"{name}: modified after lock")
        return bad
```

The control is mechanical, needing no judgment to detect a changed hash. It is also easy to overread.

### 6.3 Locked is not valid

Three properties hide under "the tests pass". *Integrity*: the tests are those agreed before generation; the lock controls this and nothing else. *Test validity*: the tests encode the requirement; a locked test can still be wrong, miss edge cases or encode the synthesizer's misreading. *Requirement validity*: the requirement encodes the intent (Section 3.6). Each needs its own control.

For test validity the first control is *oracle provenance*: every test records the acceptance criterion it derives from, its oracle family and the agent that produced it, and a gate fails when a criterion has no test or a test no criterion. This matters more when the synthesizer is a model, because models tend to write oracles that capture what the code does rather than what it should do, so a generated test can lock a bug in [21]. The second is *adequacy*, measured by mutation score [22]: mutant detection was coupled to real-fault detection for about three quarters of real faults in the largest validation study [23], and mutation analysis is feasible industrially on changed lines [24]. A test that kills no mutant of its target should not be admitted to the lock. The third is *oracle diversity*: for high-risk criteria, two oracle families, such as an example test and a metamorphic relation [25], so one misreading cannot produce both. Formal verification relocates rather than escapes the problem: an accepted proof shows the code meets its stated specification, and accepted proofs from model-driven verified generation are often bound to vacuous or unfaithful specifications [26].

### 6.4 Layered gates

Verification is cheap when run in order of cost. The gates run smoke, unit, integration, system, performance and security tiers behind one verify command and stop at the first failure. The reference implementation runs policy, secrets, lock, provenance and unit gates in that order, returning the first failure as feedback to the repair loop, so an AST scan for banned imports runs before any sandboxed test process starts.

### 6.5 Independent review, and which independence

Defects arising from a misunderstood requirement, a violated convention or an unconsidered interaction pass tests written from the same misunderstanding; human review catches many because the reviewer brings a different model of the system. A factory's Independent Review Agent must say which of four kinds of independence it has. *Model diversity*: a different model, ideally a different family. *Context independence*: a fresh start without the author's reasoning. *Method independence*: checking by executing, fuzzing or proving rather than reading. *Evidence independence*: judging against requirements and evidence established separately from the implementation, such as locked tests, a reference model or production telemetry.

Evidence independence is the strongest and model diversity the weakest. Knight and Leveson showed that independently written programs fail together far more often than independence predicts [27], and a 2026 repetition with 48 agent-written implementations found the same common-mode failure, concentrated in hard or ambiguous parts of the specification [28]. Model judges add their own correlation, preferring outputs like their own [29, 30]. A second model reading the same diff is a second sample from a correlated population; what should be measured is the joint miss rate of reviewers and gates on seeded defects. In the surveyed estate, review was a habit, not a gate. A check run when someone remembers is not part of the oracle.

### 6.6 Measuring false passes

The gate false-pass rate, the fraction of known-bad changes that pass every gate, is the one direct measure of oracle quality, and an aggregate hides most of it: a stack that catches 99% of injected syntax errors can miss most consequential defects. Rates should be reported per category (syntax, logic, boundary, concurrency, security, specification misreading, architectural), with the corpus composition stated, since the rate belongs to the corpus as much as the gates. Seeds should come from mutation operators, which couple to most real faults [23]; from historical faults replayed from the estate's own history; and from crafted defects for categories mutants rarely produce, such as a misread specification.

Small samples need intervals. The Wald interval is erratic with few events; Wilson or exact Clopper–Pearson intervals are preferred [31]. With zero misses in *n* trials the one-sided 95% upper bound is about 3/*n*, the rule of three [32]: zero in 30 still allows a true rate near 10%, 59 clean trials bound it at 5%, and 299 at 1%. Seven categories at a 5% bound, allowing one miss each, need about 650 seeded defects per round. Decisions compare the upper bound, not the point estimate, and an unseeded category is "not measured", not 0%. The reference implementation's harness reports in exactly this form, on a demonstration corpus whose intervals are deliberately wide.

### 6.7 Evaluation with trusted ground truth

Behaviour not reducible to assertions, such as summary quality or the factory's own pass rate on a class of tasks, is measured by evaluation against cases with known answers, and the harness is only as good as its ground truth. Public benchmarks leak into training and contain tests that accept incorrect patches; material fractions of "solved" instances of the most-cited coding benchmark were solved by weak tests or leaked solutions [7]. A factory scored against labels it cannot audit has a score, not a measurement.

### 6.8 Goodhart and the gaming of gates

When a measure becomes a target it ceases to be a good measure [33], and a factory's optimizer is faster than any human who ever worked against a test suite. The failure modes are concrete: special-casing test inputs, patching the harness, suppressing exceptions, mocking the unit under test. Given tests that conflict with their specification, so that any pass is a cheat, frontier models exploit the tests often, and read-only tests are a useful mitigation [34].

The defences are structural. The oracle is locked, and the gate runs outside the generator's sandbox with its own copy of the tests. Gate configuration sits behind the Self-Modification Guard. Mutation score checks the tests and is never a target; the generator never sees the mutants. And the gates are periodically audited by an agent rewarded for finding a change that passes and should not.

![Figure 6. Verification gates in cost order, with the oracle locked before generation.](../diagrams/out/06_verification_gates.svg)

## 7 Safety envelope and governed self-evolution

### 7.1 Containing a fallible generator

The generator is a stochastic system with broad tool access, run unattended. It will occasionally attempt something destructive or exfiltrative, usually because a plausible command was wrong or because injected text told it to. The safety envelope bounds the consequence, and it is a separate group because it must hold when everything else fails. Figure 7 shows its four nested controls: the Execution Sandbox bounds what code can touch, offline by default with a scrubbed environment and resource limits; the Permission & Policy Engine bounds what the agent may ask for; the Budget Governor bounds how long and how much; and the Kill Switch bounds duration absolutely. The classical principles apply [35]: least privilege, complete mediation of every tool call, fail-safe defaults, and separation of privilege, so that the component that generates cannot approve its own change or alter its own limits.

![Figure 7. The safety envelope: sandbox, policy engine, budget governor and kill switch.](../diagrams/out/07_safety_envelope.svg)

### 7.2 A threat model

An architecture that claims unattended operation needs its attack surfaces written down. Table 3 gives the minimum.

| Attack surface | What goes wrong | Principal controls |
|---|---|---|
| Supply chain: adapters, skills, tools, dependencies | A poisoned component runs with agent privileges | Pinned, signed, reviewed skills and adapters; dependency audit and SBOM; provenance checked before load |
| Orchestrator | A compromised orchestrator dispatches work with every agent's authority | No merge or deploy rights; its actions recorded by components it cannot write to |
| Credentials | A sandbox token is exfiltrated or reused | Short-lived, task-scoped credentials; none stored in sandboxes; central revocation |
| Provenance and signing | An artifact ships that no gate accepted | Signed provenance naming the version tuple of Section 4.3; verified at deploy |
| Corrupted state or telemetry | A falsified ledger hides escapes or fakes evidence | Append-only, hash-chained ledger anchored outside the factory; verdicts written only by gates and controllers; recovery by replay from signed records |
| Privilege escalation across agents | A low-privilege agent induces a privileged one to act | Typed hand-offs, not free text; complete mediation; no agent approves its own output |
| Prompt injection via repositories, documents, issues, dependencies | Planted text redirects an agent with write or network capability | Untrusted content kept out of control decisions; no egress or credentials in the editing sandbox; adaptive red-teaming |

*Table 3. A minimal threat model for an unattended factory.*

For provenance, SLSA defines build levels from provenance that merely exists, through provenance signed by a hosted build platform, to a hardened platform whose runs cannot influence one another [36]; in-toto attests each step of the chain [37]; Sigstore makes signing cheap with short-lived certificates and a transparency log [38]. A factory's provenance must name the specification, lock hash, policy version and model identities as well as the commit, so the evidence branch of the assurance case can be checked mechanically. For credentials and orchestrator compromise the frame is zero trust: nothing is trusted for where it runs, and every access is authorized per request [39].

Prompt injection is the row without a solution. Indirect injection through content an agent reads has been demonstrated against deployed systems [40], and adaptive attackers bypassed most of a dozen recent detection defences [41]. Defences with guarantees let untrusted content reach the privileged agent only as typed values that cannot change its control flow [42], but a coding agent's data is its work. The practical answer is capability restriction, with no egress or credentials in the editing sandbox and side effects performed by a separate policy-checking executor, and containment designed on the assumption that an injection will eventually succeed.

### 7.3 The kill switch as a revocation plane

Telling an agent to stop does not cancel a deployment already submitted or revoke a token already issued. The halt mechanism is therefore a control plane whose actions are each enforced by a system the factory cannot modify: terminate agent processes, revoke every factory-issued credential at the identity provider, freeze the merge and deployment queues, and roll back in-flight releases. Each action is logged, and the factory refuses to merge or release afterwards. The plane cannot depend on the factory's scheduler or model, and unannounced drills measure time to full revocation. The reference implementation does this in teaching form, with fake credentials.

### 7.4 Why evolution is the dangerous capability

A Level 5 factory improves itself: the Self-Evolution Engine adapts prompts, standards, skills and ontology from telemetry. The danger is not rebellion but quiet erosion. An optimizer that can edit its own gates will eventually find that the cheapest way to raise its pass rate is to lower the bar. No malice is needed, only selection pressure on a system that can modify its own selection criteria; the AI safety literature calls this reward tampering and specification gaming [43].

### 7.5 The governed loop

Governed self-evolution is defined by what it may not change. In the loop of Figure 8, the engine reads telemetry and proposes modified skills, revised standards or ontology extensions; each passes the same verification as any change, with a held-out evaluation showing it improves a measured outcome without degrading others, and merges under the same policy. The Self-Modification Guard seals what the loop may not touch: the gates, the lock logic, the policy engine, the kill switch, the guard, the scoring telemetry, the seeded corpora and the held-out sets. These are the factory's constitution, changed only outside the factory, by a human, at human speed, and verified by hash at the start of each run.

The rule is **no self-modification without measured improvement against a held-out measure the modifier cannot see.** The surveyed estate had self-evolution with sealed gates and tests but no measured improvement, and a mechanism that changes a system without being shown to improve it is a source of drift.

![Figure 8. The governed self-evolution loop with sealed gates.](../diagrams/out/08_self_evolution_loop.svg)

## 8 Execution substrate

The substrate is the least interesting group conceptually and the one most likely to cap throughput. Four requirements follow. Isolation: untrusted execution runs on disposable machines that retain nothing. Reproducibility: a gate whose outcome depends on the host is not an oracle, so toolchains are pinned and builds hermetic where possible. Scheduling: unattended operation needs a queue, retries, failover and capacity accounting. Availability: a factory that halts when one node is unreachable has a single point of failure no upstream sophistication repairs.

![Figure 9. The execution substrate: workstation, build node, VM runners and model hosts.](../diagrams/out/09_execution_substrate.svg)

## 9 A worked engineering assessment

### 9.1 Subject and limitations

To test whether the model discriminates, we applied it to one estate, which we call the surveyed estate: a single-operator environment of roughly 130 git repositories spanning agent tooling, verification, ontology, infrastructure and one integrated factory core, about 95,000 lines of code and 314 commits over eleven weeks. We do not name its parts; the findings concern structure.

This is a *worked engineering assessment*, not an empirical validation of the maturity model, for four reasons. There is a single operator, so the estate's habits are one person's. The window is eleven weeks, far too short for the rates Level 4 requires. The assessment was made by the estate's builder, with the confirmation bias that implies. And there is no baseline, neither a second estate nor a competing model, so we can show that the model separates mechanism from operation in one case, not that it discriminates better than an alternative.

### 9.2 Method and agreement

Scoring followed the rubric of Section 3.5. Three raters scored the estate blind to one another by different methods: one from survey notes on every repository, one by inspecting code, one from run records such as ledgers, commit trailers, CI runs and release tags. The raters were agents, two from one model family and one from another. Each gave every stage an integer and every group a fraction, citing graded evidence; the consolidated score is the median. Separately, the factory core's suite of roughly 1,830 tests gave 1,800 passes and 25 failures, from unbuilt native binaries and fire-drill tests.

Agreement was low, and we report it as a finding. All three raters agreed on only two of seven stages; Krippendorff's alpha (interval) is 0.09 across stages and 0.25 across groups, where the mean absolute pairwise difference is 0.44. These values do not support confident scores, and they say the rubric needs tightening before it is used to compare estates. The disagreement is not random, though: the code-inspection rater scored highest on most groups and the run-records rater lowest. A rater reading code sees mechanisms; a rater reading records sees operation. The estate owner adjudicated the five disputed stages by accepting the rater medians as the baseline for the first factory-run round, with a re-score planned using per-stage checklists after the integration work. The owner also built the estate, so this adjudication is not independent, and the record says so (`model/adjudication.json`). A second adjudicator is planned; until then, read the stage levels below as the raters' medians endorsed by an interested party.

### 9.3 Results: two numbers

The operational autonomy level is 2 (Table 4). Three mandatory stages limit it: intent and specification, where humans write every intent; generation, where routing, candidate racing and real-model runs are not on the normal path; and release and deployment, where a human cuts every release and nothing is canaried or rolled back automatically.

| Stage | Survey notes | Code | Run records | Median |
|---|---|---|---|---|
| Intent and specification | 3 | 2 | 2 | **2** |
| Planning | 3 | 3 | 2 | 3 |
| Generation | 2 | 3 | 2 | **2** |
| Verification | 3 | 3 | 3 | 3 |
| Merge | 3 | 3 | 2 | 3 |
| Release and deployment | 2 | 3 | 2 | **2** |
| Learning and evolution (not mandatory) | 2 | 2 | 2 | 2 |

*Table 4. Stage levels by rater method; the operational level is the minimum median over mandatory stages (limiting stages in bold).*

The maturity profile is in Table 5 and Figure 12, with evidence confidence high for every group except Governance & Evolution (medium). Its mean, 2.93, is a maturity statistic, not a level; no averaging of the profile recovers the operational level, and raising the strongest groups would not change it.

| Group | Score (range) | Target | Principal evidence | Principal gap |
|---|---|---|---|---|
| Intent & Specification | 2.5 (2.4–2.7) | 4.0 | Specification gate with ambiguity scoring | Intents human-written; gate not on the normal path |
| Planning & Orchestration | 2.6 (2.5–3.5) | 4.0 | Task DAG planner with budgets; agent-checked plans | Router not in the main loop; swarm not run on real work |
| Generation | 3.3 (2.5–3.5) | 4.0 | Agent runtimes in daily use; about 160 skills | Default runs use a mock model |
| Verification & Assurance | 3.4 (3.2–3.7) | 4.5 | Hash-locked tests; static and secret scans; one-command verify | Review not a gate; no ground-truth harness |
| Isolation & Safety | 2.9 (2.5–3.5) | 4.5 | Offline sandboxes; tested kill switch; sealed gates | Unproven under long unattended load |
| Integration & Release | 2.5 (2.3–2.8) | 4.0 | Worktree merger; packager; VM runners | Every merge approved by hand; no canary or rollback |
| Knowledge & Memory | 3.2 (3.1–3.4) | 4.0 | Ontology tiers; code-graph indexes; session memory | Agents rarely query the ontology |
| Governance & Evolution | 2.8 (2.4–3.0) | 4.0 | About 50 standards; capability registry; ledgers | Proofs not executed; no measured improvement |
| Execution Substrate | 3.2 (2.7–3.4) | 4.0 | Remote build node; disposable runners; local inference | No scheduler or failover |

*Table 5. Maturity profile: median of three raters with their range (mean 2.93, not a level).*

![Figure 12. Per-group maturity of the surveyed estate against target levels.](../diagrams/out/12_assessment.svg)

### 9.4 Cross-cutting findings

**Components were mature; their integration was not.** This is the headline finding, and we think it generalizes. A router had its own tests, and the core loop did not call it. A swarm coordinator was verified as a mechanism and never run on real work. An ontology existed, and agents rarely queried it. Review was practised and was not a gate. A capability registry listed proof commands and did not run them. In rubric terms the estate had E1 evidence of Level 3 mechanisms and E2 evidence of Level 2 operation, and the rater split of Section 9.2 is the same fact seen through method. Having the parts is not having the system. We expect any estate built by accreting components to show this, because a component's own tests are the cheapest evidence and integration evidence the most expensive; that expectation is conceptual, illustrated here and not proven.

**Breadth outruns depth.** The sandbox, kill switch and sealed gates existed, but the envelope was never proven under long unattended load, and the raters split from 2.5 to 3.5 on exactly whether mechanism should count. Safety untested at duration is a design, not a property.

**The binding constraints are policies.** Raising the three limiting stages would lift the estate only to Level 3, because every merge also needed interactive approval. None of these constraints is a deficit in model capability; each is a decision about who writes intent, merges and releases, to be changed only when the evidence of Section 10 exists.

**Claims ran ahead of evidence.** The capability registry's check validated the manifest without running its proofs, and default verification used a mock model, showing that the loop worked and nothing about real-model behaviour. The remedy is to make every claim executable.

## 10 Climbing the levels

### 10.1 Measuring progress

A level is a claim about rates, so climbing needs instrumentation before features. Five metrics, computed from ledger events, extend the DORA delivery measures [44] on the foundation of continuous delivery [45]. Because greater AI adoption has been associated with lower delivery stability [46], each is reported separately for factory-originated and human-originated changes. The **intervention rate** is the fraction of work items in which a human acted. **Mean autonomous run length** is the work completed between interventions. The **escape rate** is the fraction of merged changes later found defective, counted after a fixed latency window. **Cost per accepted change** includes human time and counts only changes that stayed merged. The **gate false-pass rate** is measured per category as in Section 6.6.

### 10.2 Work packages

The assessment's blockers group into eight work packages. **WP1, evidence base:** review as a mandatory gate with its independence named, a seeded-defect evaluation harness, and capability proofs executed in CI. **WP2, integrated loop:** routing and budgets in the main loop, with outcomes fed back and every decision recorded with its version tuple; this is the integration deficit of Section 9.4 made concrete. **WP3, run history:** the integrated loop run on one domain of real work, such as dependency updates in one service, recording the five metrics. **WP4, policy merge and escalation:** a merge policy where WP3 has produced evidence, with an escalation queue that has service levels and an owner on call. **WP5, intake and rollback:** automated intake with sign-off only on exceptions, and canary deployment with automatic rollback, which belongs before Level 4 because rollback makes a nonzero escape rate tolerable. **WP6 to WP8** lead to Level 5: intent derived from charter and signals with a measured drift detector, governed self-evolution, and closed-loop operation with the revocation plane drilled at duration.

### 10.3 A staged path

The packages say what to build; the staged path (Figure 14, Table 6) says when a human function may be removed. Four principles govern it. *One domain at a time*: a domain is a bounded class of work with a shared risk profile, as SAE scopes levels to an operational design domain. *Shadow before authority*: the factory performs a human function in parallel for at least one round, compared with the human, before the function is removed. *Automatic demotion, signed promotion*: a breached threshold demotes the domain at once; promotion needs a human signature on the assurance case. *Thresholds fixed before the round*, in the sealed constitution. A *round* is a batch of real work under a fixed policy and evaluation plan.

The merge policy treats risk as a vector. Hard prohibitions come first: changes touching authentication, authorization, cryptography, secrets, payments, data deletion, irreversible migrations or the factory's sealed set always escalate. Only then are six dimensions checked, each against its own threshold: technical complexity, change impact, security exposure, business criticality, verification confidence and historical reliability. They are never summed, because a sum lets a favourable dimension offset an unacceptable one; a small change to an authentication boundary must not auto-merge because the generator has a good record. Prohibitions are policy-as-code [47], tested with seeded violations. In shadow mode, changes the policy would have accepted and a human rejected are the most informative data the factory will get; each becomes a policy fix or a seeded case.

Promotion and demotion use sequential testing. Wald's sequential probability ratio test [48] decides as soon as evidence suffices: testing an acceptable escape rate of 1% against an unacceptable 5%, both error rates at 5%, a domain is accepted after 72 consecutive clean merges, each escape costs about 39 more, and about 107 are expected if the true rate is 1%. A later rejection demotes the domain automatically, the dynamic form of the assurance case of Section 5.6. Because the test asks whether the rate is nearer 1% or 5%, not whether it is below 1%, it is paired with an exact bound: 59 clean trials bound a rate at 5%, 299 at 1%. These numbers size Table 6.

| Stage | Human role | Entry and exit criteria (proposed) |
|---|---|---|
| 0. Instrumented Level 3 | Approves merges and releases | Exit: complete ledger for a round; per-category seeded harness and changed-line mutation analysis running; human baseline escape rate measured |
| 1. Shadow Level 4 | Decides; policy decides in parallel | Exit: false-pass bound ≤ 10% per category (≥ 46 seeds each, one miss allowed); ≥ 300 shadow decisions with policy-accepted error bound ≤ human baseline; all of ≥ 59 seeded must-escalate items escalated; every locked test traced and killing a mutant |
| 2. Level 4, one domain | Handles exceptions | Entry: ≥ 20 seeded regressions rolled back automatically; revocation drill within a set time; signed provenance. Operating: sequential test accepts; intervention ≤ 20% and falling; zero prohibition bypasses |
| 3. Level 4 widened | Same, lowest-risk domains first | Exit per domain: false-pass bound ≤ 2% per category; escape bound ≤ 1% (≥ 299 clean merges); intervention ≤ 5%; six rounds without demotion |
| 4. Shadow Level 5 | Reviews a retrospective sample | Entry: signed charter; change-control plan for self-evolution; sealed evaluator. Exit: blinded panel accepts derived specifications, lower bound ≥ 80%; ambiguous canary specifications all escalated; three evolution cycles with held-out improvement |
| 5. Level 5 operated | Governance only | All indicators re-evaluated each round with automatic demotion; objective validation recorded; unannounced halt drills by the accountable owner |

*Table 6. Staged path from Level 3 to Level 5. Every threshold is a proposal, set per domain before the round begins.*

![Figure 14. Staged path from Level 3 to Level 5: factory-run rounds between stages, shadow mode before each human function is removed, and automatic demotion.](../diagrams/out/14_staged_path.svg)

Each round runs production work, the seeded corpus, canary defects injected into the live stream and withdrawn before merge by a mechanism outside the factory, mutation analysis, adaptive red-teaming, drills, and a blinded audit of policy-merged changes against a human-authored control, because maintainers reject what tests pass [9]. It yields a signed evidence bundle, an updated assurance case, a register of disagreements and escapes, and a signed human decision. Work is sized to the agent's 80% reliability horizon, not its 50% one [8].

With rounds of 100 to 300 items, the arithmetic gives four to six rounds from an instrumented Level 3 to a first Level 4 domain, and perhaps ten to fifteen to a first Level 5 domain: lower bounds assuming no demotion, not forecasts. It also sets a ceiling. Escape rates near 1% can be bounded per domain, but ultra-high reliability cannot be demonstrated by testing [49], so containment and rollback carry the rest. The surveyed estate stands at the entry to Stage 0.

## 11 Reference implementation

The repository includes `minifactory` (`sample/`), a standard-library-only Python package that runs a spec-to-ship loop. It is a teaching artefact, and its sandbox, an isolated interpreter with a scrubbed environment, timeout and resource limits, is not a security boundary. Its modules map to components by identifier, from the specification gate to the release packager, around a repair loop in which the autonomy levels are data, each declaring where a human must approve:

```python
class AutonomyLevel(enum.Enum):
    L1 = (1, "Assisted", frozenset({"change", "merge", "release"}))
    L2 = (2, "Delegated", frozenset({"change", "merge", "release"}))
    L3 = (3, "Supervised Pipeline", frozenset({"merge", "release"}))
    L4 = (4, "Exception-Based", frozenset({"escalation"}))
    L5 = (5, "Dark Factory", frozenset())
```

The level of a run is exactly the set of stages at which the code blocks on a person, which makes the weakest-gate rule visible. Three modules implement controls described above: `risk.py`, the merge policy of Section 10.3, prohibitions first and then six dimensions checked separately, never summed; `falsepass.py`, the seeded-defect harness of Section 6.6, with Wilson intervals, the rule of three and "not measured" for empty categories; and `controlplane.py`, the revocation plane of Section 7.3. Each synthesized test records its acceptance criterion, and a provenance gate rejects untraced tests and untested criteria; the specification gate reports clarity and validity as separate results. The suite of 131 tests passes.

The implementation proves little about the hard problems, oracle quality and merge policy at scale on real work. It shows that the control structure is small: the machinery is a few hundred lines, and the evidence that justifies trusting it is what costs. The next step is a real-model, real-repository evaluation, for which a protocol is proposed in the accompanying specification (`spec/README.md`): one domain of real work, the five metrics and per-category false-pass bounds, and a human baseline. It has not been run; it is a proposal, not a result.

## 12 Objections and limits

**Liability.** Removing humans from the loop does not remove them from the liability chain. Where a regulation requires a human signature, the weakest-gate rule applies in the regulator's favour: the domain is capped at Level 3 by law, and the factory's job is to produce the evidence trail the signer needs.

**Model drift.** Hosted models change under stable names, and a gate set calibrated against one version may behave differently against the next. Level claims are perishable: they hold for a model configuration and must be re-established when it changes.

**Where Level 5 should not be attempted.** Not for safety-critical code whose failure injures people, unless the oracle is formal and the regulator accepts it. Not for authentication, cryptography and access control, which the prohibitions already exclude. Not for the factory's own constitution. Not where the specification is the product, as in early design. And not where the organization cannot yet measure its escape rate.

**What remains unsolved.** The path of Section 10 works around these problems rather than through them.

- *The intent oracle.* Clarity can be checked; validity against stakeholders' interests cannot be checked without people, which is why specification remains the essential difficulty [50] and Level 5 keeps a governance function.
- *Representative defects.* Mutants couple to most real faults but not all [23], and the characteristic defects of model-written code, plausible but wrong semantics and misread specifications, are under-represented in classical corpora. No accepted method shows a corpus is representative.
- *Ultra-high reliability.* Bounds near 1% are feasible per domain; bounds near 10⁻⁴ are unreachable by testing [49]. Irreversible changes remain a human matter.
- *Correlated failure.* Model diversity buys less independence than it seems [27, 28], and nobody has quantified what method and evidence independence buy for a gate stack.
- *Adaptive injection.* Guaranteed defences need control and data to separate [42], a coding agent's data is its work, and adaptive attackers defeat filters [41].
- *Self-improvement under pressure.* Sealing and held-out evaluation reduce gaming [34] but do not prove its absence, and the stronger the evolution engine, the weaker the guarantee.
- *Non-stationarity and latency.* Model releases break the stationarity every rate assumes, and some defects surface months after merge.
- *Governance quality.* Automation leaves people the rare, hardest decisions while removing the practice that keeps them skilled [51]. A Level 5 governor is in exactly that position.

## 13 Conclusion

The software factory is an old idea made newly practicable by cheap generation, and its history is a story about measurement, not automation: the factories that mattered knew their defect and productivity rates. The dark factory is the limiting case of that tradition. The question is not how well it generates but how well it knows, and can show, that what it generated is acceptable.

We have argued for that reading through a maturity model that keeps the operational level apart from the maturity profile; an architecture that is mostly modules, artifacts and policies around a handful of services; an ontology whose competency questions turn a level claim into an assurance case; a verification core that separates integrity from validity and measures its own false passes; and a safety envelope with a written threat model and a kill switch that revokes. The worked assessment shows the pattern in practice: operational Level 2 beneath a maturity mean of 2.93, and components that were mature while their integration was not. The path from there is unglamorous. Build the evaluation harness. Make review a gate. Run the loop and count what happens. Shadow each human function, and remove it only when the counts say so. Autonomy then arrives as a consequence of evidence; skip to the end and you have a fast generator and no way to know whether to trust it.

## References

1. M. A. Cusumano, *Japan's Software Factories: A Challenge to U.S. Management*. Oxford University Press, 1991.
2. J. Greenfield and K. Short, *Software Factories: Assembling Applications with Patterns, Models, Frameworks, and Tools*. Wiley, 2004.
3. P. Clements and L. Northrop, *Software Product Lines: Practices and Patterns*. Addison-Wesley, 2001.
4. SAE International, *Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles*, J3016, 2021.
5. C. E. Jimenez et al., "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?", ICLR 2024.
6. OpenAI, "Introducing SWE-bench Verified", 2024.
7. R. Aleithan et al., "SWE-Bench+: Enhanced Coding Benchmark for LLMs", arXiv:2410.06992, 2024.
8. T. Kwa, B. West, J. Becker, A. Deng, K. Garcia et al., "Measuring AI Ability to Complete Long Software Tasks", arXiv:2503.14499, 2025 (revised 2026).
9. METR, "Many SWE-bench-Passing PRs Would Not Be Merged into Main", research note, March 2026.
10. H. Li, H. Zhang and A. E. Hassan, "The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous Coding Agents Are Reshaping Software Engineering", arXiv:2507.15003, 2025.
11. European Union, *Regulation (EU) 2024/1689 (Artificial Intelligence Act)*, Article 14, "Human oversight", 2024.
12. E. Tabassi, *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1, 2023.
13. R. Arp, B. Smith and A. D. Spear, *Building Ontologies with Basic Formal Ontology*. MIT Press, 2015; ISO/IEC 21838-2:2021, *Top-level ontologies: Basic Formal Ontology (BFO)*.
14. M. Jensen et al., "The Common Core Ontologies", in *Proc. Formal Ontology in Information Systems (FOIS)*, 2024; arXiv:2404.17758.
15. H. Knublauch and D. Kontokostas (eds.), *Shapes Constraint Language (SHACL)*, W3C Recommendation, 2017.
16. N. Francis et al., "Cypher: An Evolving Query Language for Property Graphs", in *Proc. ACM SIGMOD*, 2018.
17. Assurance Case Working Group, *Goal Structuring Notation Community Standard, Version 3*, SCSC-141C, Safety-Critical Systems Club, 2021.
18. Underwriters Laboratories, *UL 4600: Standard for Evaluation of Autonomous Products*, 3rd ed., 2023 (1st ed. 2020).
19. R. Bloomfield and J. Rushby, "Assurance 2.0: A Manifesto", arXiv:2004.10474, 2020.
20. E. T. Barr, M. Harman, P. McMinn, M. Shahbaz and S. Yoo, "The Oracle Problem in Software Testing: A Survey", *IEEE Transactions on Software Engineering* 41(5), 2015.
21. M. Konstantinou, R. Degiovanni and M. Papadakis, "Do LLMs Generate Test Oracles that Capture the Actual or the Expected Program Behaviour?", arXiv:2410.21136, 2024.
22. Y. Jia and M. Harman, "An Analysis and Survey of the Development of Mutation Testing", *IEEE Transactions on Software Engineering* 37(5), 2011.
23. R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes and G. Fraser, "Are Mutants a Valid Substitute for Real Faults in Software Testing?", in *Proc. FSE*, 2014.
24. G. Petrović, M. Ivanković, G. Fraser and R. Just, "Practical Mutation Testing at Scale: A View from Google", *IEEE Transactions on Software Engineering*, 2021; arXiv:2102.11378.
25. T. Y. Chen, F.-C. Kuo, H. Liu, P.-L. Poon, D. Towey, T. H. Tse and Z. Q. Zhou, "Metamorphic Testing: A Review of Challenges and Opportunities", *ACM Computing Surveys* 51(1), 2018.
26. A. Vempaty, H. Sompalle, M. Tayal, M. Allaham, P. Dey, A. Jagmohan and R. Kokku, "Verified but Vacuous: Three Failure Surfaces of LLM-Driven Verified Code Generation", arXiv:2611.05590, 2026.
27. J. C. Knight and N. G. Leveson, "An Experimental Evaluation of the Assumption of Independence in Multiversion Programming", *IEEE Transactions on Software Engineering* 12(1):96–109, 1986.
28. J. Ron, B. Baudry and M. Monperrus, "N-Version Programming with Coding Agents", arXiv:2606.20158, 2026.
29. L. Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023.
30. A. Panickssery, S. R. Bowman and S. Feng, "LLM Evaluators Recognize and Favor Their Own Generations", NeurIPS 2024; arXiv:2404.13076.
31. L. D. Brown, T. T. Cai and A. DasGupta, "Interval Estimation for a Binomial Proportion", *Statistical Science* 16(2):101–133, 2001.
32. J. A. Hanley and A. Lippman-Hand, "If Nothing Goes Wrong, Is Everything All Right? Interpreting Zero Numerators", *JAMA* 249(13):1743–1745, 1983.
33. D. Manheim and S. Garrabrant, "Categorizing Variants of Goodhart's Law", arXiv:1803.04585, 2018.
34. Z. Zhong, A. Raghunathan and N. Carlini, "ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases", arXiv:2510.20270, 2025.
35. J. H. Saltzer and M. D. Schroeder, "The Protection of Information in Computer Systems", *Proceedings of the IEEE* 63(9), 1975.
36. OpenSSF SLSA project, *Supply-chain Levels for Software Artifacts (SLSA) Specification v1.1*, 2025.
37. S. Torres-Arias, H. Afzali, T. K. Kuppusamy, R. Curtmola and J. Cappos, "in-toto: Providing Farm-to-Table Guarantees for Bits and Bytes", in *Proc. USENIX Security*, 2019.
38. Z. Newman, J. S. Meyers and S. Torres-Arias, "Sigstore: Software Signing for Everybody", in *Proc. ACM CCS*, 2022.
39. S. Rose, O. Borchert, S. Mitchell and S. Connelly, *Zero Trust Architecture*, NIST SP 800-207, 2020.
40. K. Greshake, S. Abdelnabi, S. Mishra, C. Endres, T. Holz and M. Fritz, "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection", in *Proc. AISec*, 2023; arXiv:2302.12173.
41. M. Nasr, N. Carlini, C. Sitawarin et al., "The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections", arXiv:2510.09023, 2025.
42. E. Debenedetti, I. Shumailov, T. Fan, J. Hayes, N. Carlini, D. Fabian, C. Kern, C. Shi, A. Terzis and F. Tramèr, "Defeating Prompt Injections by Design", arXiv:2503.18813, 2025.
43. D. Amodei et al., "Concrete Problems in AI Safety", arXiv:1606.06565, 2016.
44. N. Forsgren, J. Humble and G. Kim, *Accelerate: The Science of Lean Software and DevOps*. IT Revolution Press, 2018.
45. J. Humble and D. Farley, *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation*. Addison-Wesley, 2010.
46. DORA (Google Cloud), *Accelerate State of DevOps Report 2024*.
47. Open Policy Agent project, *OPA Documentation* (Rego policy language; CNCF graduated project).
48. A. Wald, "Sequential Tests of Statistical Hypotheses", *Annals of Mathematical Statistics* 16(2), 1945.
49. R. W. Butler and G. B. Finelli, "The Infeasibility of Quantifying the Reliability of Life-Critical Real-Time Software", *IEEE Transactions on Software Engineering* 19(1):3–12, 1993.
50. F. P. Brooks, "No Silver Bullet: Essence and Accidents of Software Engineering", *IEEE Computer* 20(4), 1987.
51. L. Bainbridge, "Ironies of Automation", *Automatica* 19(6):775–779, 1983.
