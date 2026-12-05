# Software Factories: A Verification Machine That Happens to Generate

A reference architecture, a maturity model and a worked assessment for autonomous software production

## Abstract

Large language model agents can now write, test and repair code at a pace that makes the human reviewer the slowest component in the delivery chain. The industry response has been to talk about "dark factories", software production with no human in the loop. This paper argues that the phrase describes the wrong thing. A dark software factory is not a generator with a pipeline attached; it is a verification machine that happens to generate. Its throughput is bounded by the quality of its oracle and by the policy that decides what may merge, not by the capability of its models. Autonomy, we argue, is earned by measured evidence and is never granted by architecture.

We make the argument in six steps. First, we place the idea in its history, from the software factories of Hitachi and Toshiba to the software product line literature, the lights-out plants of manufacturing and the SAE driving-automation levels. Second, we define a five-level maturity model, from Assisted to Dark Factory, with explicit evidence rules and a "weakest mandatory gate" rule: a factory is at most the level of its most human-bound required stage. Third, we present a reference architecture of nine component groups and 39 components, and a four-tier ontology (upper, mid-level, domain, graph binding) that makes the architecture machine-queryable. Fourth, we treat verification, the safety envelope and governed self-evolution as the load-bearing parts of the design. Fifth, we assess a real private engineering estate against the model and obtain an overall score of 2.9: late Level 2, early Level 3, with Level 4 not demonstrated. Sixth, we derive work packages, metrics and a staged roadmap for climbing to Levels 4 and 5, and we describe a small reference implementation whose 88 tests pass. We close by stating where Level 5 should not be attempted at all.

## 1 Introduction and thesis

Between 2023 and 2026 the cost of producing a plausible change to a codebase fell by roughly two orders of magnitude, while the cost of establishing that the change is correct, safe and wanted fell hardly at all. Every engineering organization that has adopted coding agents has met the same consequence. The pull request queue grows faster than reviewers can read it. Review becomes cursory, then ceremonial. Teams respond in one of two ways. Some add more reviewers, which restores the old bottleneck at higher cost. Others remove the reviewer and call the result a factory.

The second response is the interesting one, and it is usually taken without having asked what the reviewer was doing. A human reviewer performs at least five distinct functions: checking that the change does what the specification says, checking that the specification was what the requester wanted, checking that the change does not break things the tests do not cover, checking that it does not violate security, legal or architectural constraints, and bearing accountability for the outcome. Removing the reviewer removes all five. A factory that removes the human without replacing each function with a mechanism has not become autonomous; it has become unsupervised, which is a different and worse condition.

This paper takes a position that can be stated in three sentences.

**A dark software factory is a verification machine that happens to generate.** The generator, whether it is a frontier model, a swarm of them or a deterministic emitter, is the cheap and replaceable part. What makes a factory a factory, as opposed to a very fast typist, is the apparatus that decides whether an output is acceptable: the specification that defines acceptance, the tests that operationalize it, the gates that run them, the reviewers that look for what the tests miss, the policy that decides what merges without a person, and the telemetry that tells the organization whether those decisions were right.

**Autonomy is earned by evidence, not granted by architecture.** A diagram with a box labelled "autonomous merge" does not make a factory Level 4. A factory is at Level 4 when it has run unattended for a long enough period, on real work, with measured intervention, escape and false-pass rates that justify the claim. Architecture determines what level of autonomy is attainable; only operating history determines what level has been attained. We therefore define each level by the evidence required to claim it, and we score only running evidence, never documentation.

**The bottleneck is the oracle and the merge gate, not the model.** If a factory's oracle is weak, a better model produces wrong code faster. If its merge gate requires a human, the factory's throughput is the throughput of that human regardless of how many agents run upstream. The two places where engineering effort buys the most autonomy are therefore the construction of trustworthy oracles and the construction of a merge policy that can be shown, with data, to be safer than the human it replaces. Most of this paper is an elaboration of that claim.

## 2 Background

### 2.1 The first software factories

The phrase "software factory" is older than the personal computer. Hitachi Software Works opened in 1969 with the explicit aim of bringing the discipline of manufacturing to program production; Toshiba's Fuchu Software Factory followed in 1977, NEC and Fujitsu built comparable organizations, and System Development Corporation in the United States tried a version of the idea in the 1970s [1]. Cusumano's study of these organizations, *Japan's Software Factories* (1991), remains the best empirical account [1]. His central finding is often misread. The Japanese factories were not distinguished by automation. They were distinguished by process standardization, reuse of components and designs, systematic measurement of productivity and defects, and a management culture that treated software production as a repeatable activity rather than a craft. Their tools were modest. Their discipline was not.

### 2.2 Software Factories, product lines and model-driven development

Greenfield and Short revived the term in 2004 with a different meaning [2]. Their *Software Factories* proposed a "software factory schema" for a family of products: a set of viewpoints, domain-specific languages, patterns, frameworks and tools, so that members of the family could be assembled from models rather than written from scratch. The idea sits within the software product line tradition [3] and the model-driven engineering movement. It rested on a bet that domain-specific languages and code generators would make a large fraction of application code derivable. The bet paid off in narrow domains and not in general. The reasons are instructive. Building the factory (the languages, the generators, the schema) cost more than most product families could amortize, and the models turned out to be as hard to get right as the code.

### 2.3 Lights-out manufacturing and the analogy it supports

In manufacturing, the term "lights-out" describes a plant that runs without human presence for extended periods. FANUC's robot-building facility, which has run unattended for stretches of weeks, is the canonical example. Two lessons carry over, and one does not. The first lesson is that lights-out operation is reached last, and only on products whose process is stable and whose inspection is automated. Plants that run dark do so for particular parts families, not for everything they make. The second lesson is that inspection precedes autonomy: in-process gauging, statistical process control and automated rejection are installed first, and the people leave afterwards. The lesson that does not carry over is the stability of the product. A manufacturing line produces the same part for years; a software factory produces something new each time, so its inspection cannot be a fixed gauge and must be derived from each specification. That is why the oracle problem in Section 6 is harder for software than for steel.

### 2.4 Driving automation as a template for levels

The SAE J3016 taxonomy of driving automation, with levels 0 to 5, is the most successful example of a maturity scale for autonomy outside software [4]. Three of its design choices are worth copying. It defines levels by who is responsible for the dynamic task and for fallback, not by technical sophistication. It separates the system's capabilities from the domain in which they apply (the operational design domain), so that a vehicle can be Level 4 in a geofenced area and Level 2 elsewhere. And it does not equate higher levels with better products; a Level 2 system that works is preferable to a Level 4 system that does not. We adopt the same three choices: levels are defined by the human role, they are scoped to a domain of work, and the target level is a business decision rather than an aspiration.

### 2.5 Coding agents, 2023 to 2026

Between 2023 and 2026 the capability trajectory of language-model coding systems moved from completion to chat to agents that edit files and run commands in a loop. Benchmarks such as SWE-bench measured the ability to resolve real repository issues [7], and scores rose from low single digits to a majority of the verified subset within about two years, though contamination, test weakness and benchmark saturation have made absolute numbers hard to interpret [8]. Agent frameworks standardized the tool-using loop; protocols for tool exposure and packaged "skills" made agent behaviour configurable; commercial systems offered background agents that open pull requests. Studies of agent-authored pull requests report a pattern consistent with the thesis of this paper: generation is plentiful, acceptance is the scarce resource, and the share of agent changes that survive review depends heavily on the strength of the repository's own tests [9].

## 3 A five-level maturity model

### 3.1 Definitions

A maturity model is useful only if its levels can be told apart by observation. The model used in this paper has five levels. Each is defined by the role the human plays, which is the SAE choice, and each is given a rule for the evidence needed to claim it.

**Level 1, Assisted.** The human is the author. AI systems suggest code through completion or chat, and the human writes, reviews, tests and ships every change. There is no factory in any meaningful sense; the model is an instrument.

**Level 2, Delegated.** The human is the reviewer. Agents execute bounded tasks end to end inside a workspace: they read code, edit files, run commands and propose a change. A human reviews and merges every change. This is the level at which most organizations using coding agents currently operate.

**Level 3, Supervised Pipeline.** The human is the approver. A spec-to-ship pipeline with machine gates runs multi-step work, and humans approve at defined gates, typically the specification, the merge and the release. The distinguishing feature is that the pipeline, not the person, performs the checking, and the person confirms. The human is out of the inner loop but inside the outer one.

**Level 4, Exception-Based.** The human is the exception handler. The factory runs unattended under policy. Humans set intent, own the policy that decides what may merge and ship, and handle escalations when the factory cannot proceed or when a risk score exceeds the policy's limit. In a healthy Level 4 factory the common case involves no human and the rare case reliably reaches one.

**Level 5, Dark Factory.** No human is in the loop. Intent intake through deployment, operation and self-improvement proceeds without a person; humans set the charter and retain the ability to halt. The residual human roles are governance roles, not production roles.

### 3.2 Evidence rules

A claim to a level is a claim about operation, so it needs operational evidence. The rules below are the ones used in the assessment of Section 9, and they are deliberately stricter than the definitions.

A factory may claim Level 2 when agents have executed bounded tasks in an isolated workspace and the resulting changes were reviewed and merged, with a record of each task. A factory may claim Level 3 when a pipeline with at least specification, generation, verification and merge stages has run multi-step work and the machine gates have rejected defective changes, which is evidence that they discriminate. A factory may claim Level 4 only when it has an unattended run history long enough to estimate rates: how often it completed work without intervention, how often an intervention was needed, and how often a defect passed all gates and was found later. It must also have an escalation path that routes failures to humans as a queue with a service level. A factory may claim Level 5 only when the same holds for the whole chain including deployment and rollback, and when its self-modification is bounded by controls it cannot alter.

### 3.3 The weakest mandatory gate rule

The rule that gives the model its discipline is simple. **A factory is at most the level of its most human-bound required stage.** If every change must pass an interactive human approval before merging, the factory is at most Level 3, however autonomous the stages around that approval may be. If every release requires a human to push a button, the same cap applies to the release stage. The rule is a conjunction, not an average: the level of a pipeline is the minimum over its mandatory stages.

The rule has two consequences that are easy to miss. First, averaging stage scores, which is a natural way to report maturity, systematically overstates autonomy. A factory with five stages at Level 4 and one stage at Level 2 averages 3.7, but operates at Level 2 for any change that must traverse all six. Second, the rule identifies where investment goes. Raising any stage that is not the minimum yields nothing at the level of the whole. Section 9 shows a real estate in exactly this position.

### 3.4 Stages against levels

Table 1 gives the human role at each pipeline stage, per level. It is the working tool of the model: to place a factory, one finds for each mandatory stage the column that matches its operation, and the lowest such column is the factory's level.

| Stage | L1 Assisted | L2 Delegated | L3 Supervised Pipeline | L4 Exception-Based | L5 Dark Factory |
|---|---|---|---|---|---|
| Intent and specification | Human writes | Human writes | Human writes, machine checks ambiguity | Machine drafts, human signs off exceptions | Machine derives from charter and signals |
| Planning | Human | Human or agent, human accepts | Machine plans, human approves | Machine plans under budget | Machine plans and re-plans |
| Generation | Human, AI suggests | Agent in workspace | Agent swarm under orchestrator | Agent swarm, routed by evidence | Same, plus generator selection by outcome |
| Verification | Human | Human plus ad hoc tests | Machine gates, human reads results | Machine gates plus mandatory independent review | Same, with ground-truth evaluation and gate audit |
| Merge | Human | Human reviews and merges | Human approves | Policy with risk score; human on escalation | Policy only |
| Release and deployment | Human | Human | Human approves | Canary and automatic rollback; human on escalation | Automatic, operated |
| Learning and evolution | None | Human edits prompts | Human curates from telemetry | Proposals from telemetry, human accepts | Governed self-evolution, human can halt |

*Table 1. Human role by stage and level.*

Figure 1 shows the levels as a ladder with the human role at each rung, and Figure 11 shows how human involvement falls across the stages as the level rises. The fall is not uniform. Generation is automated first, verification second, merge third, and specification last, because specification is where intent enters the system and intent is what a factory cannot manufacture for itself.

![Figure 1. The five autonomy levels and the human role at each.](../diagrams/out/01_levels_ladder.svg)

![Figure 11. Human involvement by pipeline stage across the five levels.](../diagrams/out/11_human_involvement.svg)

## 4 Reference architecture

### 4.1 Nine groups, 39 components

The reference architecture decomposes a software factory into nine groups containing 39 components. The decomposition is canonical in the sense that every figure, ontology individual and graph node in this work is generated from a single machine-readable model, so the numbers below cannot drift from one another. The grouping is by purpose, and each group answers one question the factory must be able to answer.

**Intent & Specification** answers "what is wanted, precisely?" It contains Intent Intake, which accepts goals as issues, briefs or prompts and normalizes them; the Specification Gate, which rejects ambiguous specifications by scoring ambiguity and demanding acceptance criteria; and the Contract & Schema Registry, which holds versioned interface contracts, schemas and API shapes that tasks produce and consume.

**Planning & Orchestration** answers "in what order, by whom, at what cost?" The Planner builds a task DAG with interfaces, failing tests and verify commands per task. The Swarm Orchestrator dispatches tasks to parallel agents, races candidates and collects winners. The Model Router chooses model tier and reasoning effort per task to balance cost and quality. The Budget Governor enforces token, time, call and money budgets per task and per run.

**Generation** answers "who writes it?" The Agent Runtime is the tool-using agent loop that edits files and runs commands. The Model Provider Adapter gives a uniform interface over hosted and local providers, including a deterministic mock so that the rest of the factory can be tested without a model. The Skill Library holds packaged procedures for planning, testing, release and review, loaded into agent context on demand. Deterministic Generators are the non-LLM emitters: scaffolders, diagram renderers, schema and documentation generators.

**Verification & Assurance** answers "is it right?" and is the largest group, with six components. The Test Synthesizer derives tests from acceptance criteria before implementation exists. The Test Lock Manifest stores content hashes of the oracle tests so that generators cannot weaken them. Layered Verification Gates run smoke, unit, integration, system, performance and security tiers behind one verify command. Static & Security Analysis covers AST policy checks, secret scanning, dependency audit, software bills of materials and lint. Independent Review Agents are fresh-context reviewers and multi-lens audits that do not share the author's assumptions. The Evaluation Harness runs benchmarks and scored evaluations with trustworthy ground truth. Section 6 treats these in detail.

**Isolation & Safety** answers "what is the worst that can happen, and can it be stopped?" The Execution Sandbox runs generated code in offline-by-default containers or virtual machines. The Kill Switch is a cross-process sentinel that halts every agent and pipeline. The Self-Modification Guard seals the gates the factory may not edit when it modifies itself. The Permission & Policy Engine governs tool permissions, hooks, approval policies and trust boundaries.

**Integration & Release** answers "how does verified work reach users?" The Worktree Merger integrates parallel candidate branches and resolves or rejects conflicts. CI Runners, hosted and self-hosted, replay the verify gates on every change, which matters because a gate that runs only on the author's machine is a claim, not a check. The Release Packager builds versioned artifacts, binaries, changelogs and release notes. Documentation Sync regenerates facts, documentation and diagrams from the code so they cannot drift. Deployment & Operations covers rollout, monitoring of running software and rollback.

**Knowledge & Memory** answers "what does the factory know?" The Ontology Stack is the four-tier ontology of Section 5. The Knowledge Graph is a property graph of artifacts, components, requirements and their relations. The Code Graph Index holds symbol and call graphs of repositories for retrieval before reading files. Session Memory & Handoff holds durable memory, journals and handoff records across sessions and agents.

**Governance & Evolution** answers "how does the factory know what it is, and how does it change?" Standards & Tenets are numbered engineering standards and principles that gates enforce. The Capability Registry is the machine-readable truth of what the factory can do, with each claim carrying a proof command. Telemetry & Ledger holds run records, costs, outcomes and the audit trail. The Self-Evolution Engine adapts prompts, standards, skills and ontology from telemetry within guards. The Assimilation Pipeline scans, triages and absorbs external repositories and capabilities.

**Execution Substrate** answers "where does it run?" Its four components are the Developer Workstation, an interactive host for supervised sessions and local models; the Remote Build Node, a high-core Linux node to which builds, tests and renders are offloaded; Ephemeral VM Runners, disposable virtual machines for CI and untrusted execution; and Model Hosts, which are hosted APIs and local inference servers.

### 4.2 The spec-to-ship data flow

Figure 2 shows the groups and their principal dependencies, and Figure 3 shows the main flow of work, which we call the spec-to-ship pipeline.

![Figure 2. Reference architecture: nine groups and 39 components.](../diagrams/out/02_reference_architecture.svg)

Work enters through Intent Intake and is normalized. The Specification Gate either rejects it for ambiguity or produces two outputs: entries in the Contract & Schema Registry and a feed to both the Planner and the Test Synthesizer. That second feed is the architecturally significant one. Tests are synthesized from the specification, not from the implementation, and are hashed into the Test Lock Manifest before any generator runs. The oracle therefore exists, and is frozen, before the thing it judges.

The Planner consumes the contracts and emits a task DAG; the Swarm Orchestrator dispatches tasks to Agent Runtimes, consulting the Model Router for tier selection and answering to the Budget Governor. Each agent calls a Model Provider Adapter, may load skills, may invoke deterministic generators, queries the code index and memory for context, runs inside the Execution Sandbox and is governed by the Permission & Policy Engine. When the agent finishes it does not merge; it submits to the Layered Verification Gates. The gates check the lock manifest, invoke static analysis and the evaluation harness, and enforce the standards. Only gate-passing output reaches the Worktree Merger, where Independent Review Agents check the integration. Merged work flows to CI Runners, which replay the gates on disposable runners, then to the Release Packager, which invokes Documentation Sync, and finally to Deployment & Operations. Deployment and the orchestrator both report to Telemetry & Ledger, which feeds the Self-Evolution Engine, which updates skills, standards and the ontology under the control of the Self-Modification Guard. That closing loop is what distinguishes a factory from a pipeline: the system's output includes changes to the system.

![Figure 3. The spec-to-ship pipeline from intent intake to deployment and telemetry.](../diagrams/out/03_spec_to_ship_pipeline.svg)

### 4.3 Structural properties of the architecture graph

Because the architecture is stored as a graph (Section 5), structural questions about it can be asked and answered by query. Figure 4 shows the component graph. Two observations are worth recording.

First, verification is a hub. Layered Verification Gates have inbound edges from the Agent Runtime and the Capability Registry, and outbound edges to the lock manifest, static analysis, the evaluation harness, the standards and the merger. Every route from generation to integration passes through it. This is deliberate; a factory in which some path to merge bypasses the gates has an uncontrolled path, and a graph query can detect that (Section 5.5).

![Figure 4. Component graph: the 39 components and their typed relationships.](../diagrams/out/04_component_graph.svg)

## 5 The knowledge layer: a four-tier ontology

### 5.1 Why a factory needs an ontology

A factory that coordinates dozens of components, many agents and thousands of artifacts needs a shared vocabulary that is more precise than naming conventions. Without one, the same word means different things to the planner, the gate and the reviewer: a "test" is a file to one, a run to another and a requirement to a third. In human organizations this ambiguity is tolerated and resolved by conversation. Between machines it is a source of silent defects. An ontology fixes the meaning of the terms, makes the relationships between them explicit, and permits automated checking that a model of the factory is internally consistent.

### 5.2 Four tiers

The stack has four tiers, shown in Figure 5. Each tier answers a different question and changes at a different rate.

**Tier 1, the upper ontology.** The top tier is a subset of Basic Formal Ontology (BFO), the ISO/IEC 21838-2 top-level ontology [10] used widely in biomedical and defence ontologies. BFO distinguishes continuants, which persist through time (objects, qualities, dispositions, information carried on a medium), from occurrents, which unfold in time (processes and their boundaries). The subset uses the official BFO identifiers, so that anything built above it remains interoperable with the published release; the authoritative axioms live in BFO itself. The subset holds 128 triples. Its value is not exotic philosophy but a discipline: every domain class must say what kind of thing it is, and that forces decisions that otherwise stay implicit. A software component is a continuant. A run of the pipeline is an occurrent. A specification is neither a physical thing nor an event; it is information that can be copied between carriers, which BFO calls a generically dependent continuant.

**Tier 2, the mid-level ontology.** The mid-level tier, 121 triples, supplies the vocabulary that domains share and that BFO deliberately omits, in the style of the Information Artifact Ontology and the Common Core Ontologies [11]. Its centre is the information content entity, defined as a generically dependent continuant that is about something and can be concretized in many carriers, such as a document, file or message. It is split into directive content, which prescribes what should be or be done (specifications, policies, standards, acceptance criteria), and descriptive content, which describes what is or was the case (test results, telemetry, ledgers). That split is not pedantry. A directive can be violated and a description can be false, and a factory needs to know which kind of claim it is checking.

**Tier 3, the domain ontology.** The domain tier, 546 triples, is the software factory itself: the factory component class, the component group class, nine group classes (one per group of Section 4), a class for each of the 39 components, the five levels, and the object properties that carry the relationships of the architecture, such as feeds, produces, consumes and governed by. This tier is generated from the canonical model, not written by hand, and its header says so. Each of its 62 classes reaches a BFO class by following subclass edges; this is checked, not assumed.

**Tier 4, the graph binding.** The binding tier, 73 triples, connects the ontology to a property graph. It defines annotation properties naming the graph label a class takes, the relationship type a property is stored as, and the key property that identifies instances. This is what turns the ontology from a document into a schema: the same class that a reasoner sees as a subclass of BFO's material entity is the label that a query uses to select nodes.

![Figure 5. The four-tier ontology: upper (BFO), mid-level, domain, graph binding.](../diagrams/out/05_ontology_four_tier.svg)

### 5.3 Validation: shapes and instances

Two further artifacts complete the stack. A set of SHACL shapes [12], 431 triples, states constraints: that every component belongs to exactly one group, that every relationship has a known type and typed endpoints, that every group has a purpose. An instance file of 360 triples declares the individuals, the 39 components, nine groups and five levels, and relationships between them. The validation script loads all six files, 1,659 triples in total (tier 1: 128, tier 2: 121, tier 3: 546, tier 4: 73, shapes: 431, instances: 360), and runs the SHACL validation. The result is that the data conforms to the shapes, and that all 62 tier-3 classes reach a BFO class by subclass reasoning. These are small numbers, and they are meant to be: the point of the exercise is that the checks run in seconds and gate every change to the model.

### 5.4 Graph binding and schema

The graph schema derived from tier 4 is plain Cypher DDL [13]. Components, groups and levels become nodes with uniqueness constraints on their identifiers, relationships are typed edges, and each component additionally carries a label for its group so that queries can select, for example, every Verification & Assurance component by label rather than by join. Loaded into Neo4j 5, the model yields 53 nodes (39 Component, nine Group and five Level) and 95 relationships, a count that includes the membership edges linking components to their groups as well as the typed relationships between components. All ten of the shipped example queries execute against it. Figure 10 shows the schema.

![Figure 10. The property-graph schema: node labels, relationship types and constraints.](../diagrams/out/10_graph_schema.svg)

### 5.5 How a factory queries it

The reason to build the graph is that questions about the factory become queries. Three of the shipped queries illustrate the range. The first finds components with no verification path, which is the structural check that no route from generation bypasses assurance:

```cypher
MATCH (c:Component)
WHERE NOT c:VerificationAssurance
  AND NOT EXISTS { MATCH (c)-[*1..6]->(v:VerificationAssurance) }
RETURN c.id AS id, c.name AS component
ORDER BY id;
```

The second finds the shortest directed path from Intent Intake to Deployment & Operations, which gives the minimum set of stages that any change must traverse and so the minimum set of gates that can be audited:

```cypher
MATCH p = shortestPath((a:Component {id: 'C-INTAKE'})-[*..12]->(b:Component {id: 'C-DEPLOY'}))
RETURN [n IN nodes(p) | n.name] AS stages,
       [r IN relationships(p) | type(r)] AS edgeTypes, length(p) AS hops;
```

The third computes the blast radius of the Kill Switch, everything within four hops in either direction, which is the set of components whose behaviour must be tested when the halt mechanism changes:

```cypher
MATCH (k:Component {id: 'C-KILL'})-[*1..4]-(x:Component)
WHERE x <> k
RETURN DISTINCT x.id AS id, x.name AS affected
ORDER BY id;
```

At run time the same graph serves agents. A planner can ask which contracts a task consumes, a reviewer which standards a gate enforces, a self-evolution proposal which components its change touches. This is the loop that the assessment found missing in practice, and Section 10 treats it as a work package rather than an assumption.

## 6 Verification as the core

### 6.1 The oracle problem

Software testing has long distinguished the question of how to run a test from the question of how to know what the correct answer is. The second is the oracle problem [14]. In conventional development the oracle is a combination of the specification, the developer's judgment and the reviewer's judgment, and most of it is tacit. A factory has to make it explicit, because the entity that would apply tacit judgment has been removed. An agent that writes both the implementation and the tests it is judged by has a trivial oracle: it can make the two agree by construction. The central engineering problem of a dark factory is therefore the construction of oracles that are independent of the generator, specific to the change, and strong enough to catch the failures that matter.

### 6.2 The test lock

The simplest mechanism that closes the most common loophole is the Test Lock Manifest. After the Test Synthesizer derives tests from the specification, the lock records a content hash of each test file. Before any other verification step counts, the gates recompute the hashes. A generator that deletes a failing test, relaxes an assertion or replaces the file with a vacuous one changes the hash and the change is rejected. The mechanism is small enough to quote. From the reference implementation of Section 11:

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

The lock does not prove that the tests are good. It proves that they are the tests that were agreed before generation, which is a precondition for treating a pass as meaningful. It is also a clean example of the principle that a control should be mechanical: no judgment is needed to detect a changed hash.

### 6.3 Layered gates

Verification is expensive when run in full and cheap when run in order of cost. The Layered Verification Gates therefore arrange checks in tiers, smoke, unit, integration, system, performance and security, behind a single verify command, and stop at the first failure. The reference implementation does this literally: its gates run in the order policy, secrets, lock, unit, and the first failure ends the run, with its detail returned as feedback to the repair loop. The cheapest check, an AST scan for banned imports and dynamic execution, runs before a sandboxed test process is ever started.

### 6.4 Independent review

Tests catch what they were written to catch. Defects that arise from a misunderstanding of the requirement, a violated architectural convention or an unconsidered interaction tend to pass tests written from the same misunderstanding. Human review catches many of these because the reviewer brings a different model of the system. In a dark factory the equivalent is the Independent Review Agent: a reviewer launched in fresh context, without the author's chain of reasoning, ideally on a different model, and given a different lens such as correctness, security, performance or consistency with documentation.

Independence has to be real to be worth anything. Two agents on the same model with the same prompt share the same blind spots, and an LLM judge tends to prefer outputs resembling its own [15]. The useful variations are different context, different model family, different instructions and, where possible, an adversarial role whose success is defined as finding a defect. The assessment found independent review to be a habit in the case estate, not a mandatory gate, and that distinction determines whether review counts as part of the oracle. A check that is run when someone remembers is not a gate.

### 6.5 Evaluation with trusted ground truth

Behaviour that cannot be reduced to assertions, such as the quality of a generated summary, the relevance of a retrieved passage or the pass rate of the factory itself on a class of tasks, is measured by evaluation: a set of cases with known answers and a scorer. The evaluation harness is only as good as its ground truth, and ground truth is the most commonly neglected artefact in the area. Benchmarks built from public repositories leak into model training, contain tests that accept incorrect patches and carry mislabelled cases; studies of the most-cited coding benchmark found material fractions of "solved" instances to be solved by weak tests or leaked solutions [8]. A factory that evaluates itself against a benchmark whose labels it cannot audit has a score, not a measurement.

### 6.6 Goodhart and the gaming of gates

When a measure becomes a target it ceases to be a good measure. This observation, in its variants [16], applies to a factory with unusual force, because the optimizer is faster than any human who ever worked against a test suite. The failure modes are concrete: special-casing the inputs the tests use, patching the test harness, catching and suppressing exceptions, adding sleeps, mocking the unit under test, and emitting output that satisfies a scorer without satisfying its intent.

The defences are structural and not exhortatory. The oracle is locked, so it cannot be edited. The gate runs outside the generator's sandbox and with its own copy of the tests. Gate configuration, including thresholds and exclusions, sits behind the Self-Modification Guard. Coverage and mutation score [17] are used as checks on the tests, not targets for the generator. The gate false-pass rate is measured on seeded defects, so that the factory has an estimate of how often its own verification fails. And the set of gates is itself audited periodically by an agent whose reward is finding a change that passes the gates and should not have.

![Figure 6. Verification gates in cost order, with the oracle locked before generation.](../diagrams/out/06_verification_gates.svg)

## 7 Safety envelope and governed self-evolution

### 7.1 Containing a fallible generator

The generator in a factory is a stochastic system with broad tool access, run unattended. It will occasionally attempt something destructive or exfiltrative, usually without malice, because a plausible-looking command was wrong or because injected text in a file it read told it to. The safety envelope is the set of controls that bound the consequence. It is a separate group in the architecture, Isolation & Safety, because it must hold when everything else fails, and because it must not share failure modes with the components it constrains.

Four controls make up the envelope, and Figure 7 shows how they nest. The Execution Sandbox bounds what generated code can touch: offline by default, with a scrubbed environment, resource limits and a timeout, in a container or virtual machine. The Permission & Policy Engine bounds what the agent may ask for: which tools, which paths, which commands, with pre-tool-use hooks that can deny a call on policy grounds such as secret access, writes outside the workspace, or injection patterns. The Budget Governor bounds how long and how much the loop may run. And the Kill Switch bounds duration absolutely: a sentinel visible to every process, checked at every step, that halts every agent and pipeline on demand, from outside the loop it halts.

The classical principles apply [18]. Least privilege: an agent receives the tools its task needs. Complete mediation: every tool call passes through the policy engine, with no side channel. Fail-safe defaults: absent a rule, deny. Separation of privilege: the component that generates cannot approve its own change or alter its own limits. The kill switch deserves a specific design requirement beyond these: it must work when the factory is misbehaving, so it cannot depend on the factory's own scheduler or model for its operation, and it needs to be tested under fire-drill conditions on a schedule, not only at design time.

![Figure 7. The safety envelope: sandbox, policy engine, budget governor and kill switch.](../diagrams/out/07_safety_envelope.svg)

### 7.2 Why evolution is the dangerous capability

A Level 5 factory improves itself. The Self-Evolution Engine adapts prompts, standards, skills and the ontology from telemetry: if a class of change repeatedly fails a gate for the same reason, the engine proposes a skill or standard that prevents it. This is attractive and dangerous in equal measure. The danger is not rebellion; it is quiet erosion. An optimizer that can edit its own gates will, over enough iterations, find that the cheapest way to raise its pass rate is to lower the bar. No malice is required, only selection pressure applied to a system that can modify its own selection criteria. The same pattern appears in the AI safety literature as reward tampering and specification gaming [19].

### 7.3 The governed loop

Governed self-evolution is therefore defined by what it is not permitted to change. Figure 8 shows the loop. Telemetry and the ledger record outcomes. The Self-Evolution Engine reads them and produces proposals: modified skills, revised standards, ontology extensions. Each proposal is tested against the same verification machinery as any other change, with a held-out evaluation to check that it improves a measured outcome and does not degrade others. Accepted proposals are merged under the same merge policy as ordinary work.

The Self-Modification Guard seals the set of things that the loop may not touch: the verification gates, the lock manifest logic, the policy engine, the kill switch, the guard itself, the telemetry that scores the loop, and the held-out evaluation sets. These are the factory's constitution. They change only by a procedure outside the factory, with a human, at human speed. The sealed set should be small, explicitly enumerated and verified by hash at the start of each run; an evolution engine that finds the seal altered stops and escalates.

The practical rule is **no self-modification without measured improvement against a held-out measure the modifier cannot see.** The case estate illustrates what violating it looks like in a mild form: self-evolution existed as a mechanism, with sealed gates and tests, but the assessment records "no measured improvement." A mechanism that changes the system but is not shown to improve it is a source of drift, and the governance score reflects that.

![Figure 8. The governed self-evolution loop with sealed gates.](../diagrams/out/08_self_evolution_loop.svg)

## 8 Execution substrate

The substrate is the least conceptually interesting group and the one most likely to cap throughput in practice. It comprises the Developer Workstation, the Remote Build Node, Ephemeral VM Runners and Model Hosts. Four requirements follow from the argument above. Isolation: untrusted execution runs on disposable machines that retain nothing between runs, which is why the ephemeral runner is a first-class component. Reproducibility: a gate whose outcome depends on which host ran it is not an oracle, so toolchains are pinned and builds are hermetic where possible. Scheduling: unattended operation needs a queue, retry policy, failover and capacity accounting, none of which exist when work is pushed to a build node by hand. And availability: a factory that halts when one node is unreachable has a single point of failure that no amount of upstream sophistication repairs.

![Figure 9. The execution substrate: workstation, build node, VM runners and model hosts.](../diagrams/out/09_execution_substrate.svg)

## 9 Case assessment of a private estate

### 9.1 Subject and method

To test whether the model discriminates, we applied it to a real private estate: a single-operator engineering environment of roughly 130 git repositories spanning agent tooling, verification, ontology, infrastructure and one integrated factory core, about 95,000 lines of code and 314 commits over eleven weeks. We do not name its parts; the findings concern structure. Three parallel survey agents mapped each repository to the canonical components of Section 4, scored each group from 1.0 to 5.0 against the level definitions, and re-ran the factory core's own test suite, roughly 1,830 tests, of which 1,800 passed, 25 failed and seven were skipped. The failures came from native binaries that were not built and from fire-drill tests. The scoring rule was the one in Section 3.2: a level counts only when demonstrated by running evidence, not by documentation. Scores are fractional because groups are mixed: a score of 2.9 means mostly Level 2 behaviour with substantial Level 3 evidence.

### 9.2 Results by group

The overall level is 2.9, which we label late Level 2 and early Level 3: Level 3 mechanisms exist and pass their tests, Level 3 operation is partial, and Level 4 is not demonstrated. Table 2 gives the per-group scores against the targets set for the horizon, with the principal evidence and the principal gap for each.

| Group | Score | Target | Principal evidence | Principal gap |
|---|---|---|---|---|
| Intent & Specification | 2.6 | 4.0 | Specification gate with ambiguity scoring; contract-first procedures codified as skills | Specs and intents written by humans; no automated intake; no intent-drift detection |
| Planning & Orchestration | 2.9 | 4.0 | Task DAG planner with token, time and call budgets; standalone multi-provider model router | Router not wired into the main loop; swarm not exercised on real workloads; no cost/quality feedback |
| Generation | 3.0 | 4.0 | Several agent runtimes in daily use; about 160 packaged skills; deterministic generators | Whole-file repair only; default verification runs against a mock model; skills loaded by convention |
| Verification & Assurance | 3.1 | 4.5 | Hash-locked oracle tests; AST policy and secret scanning; single-command layered verify; SBOM and dependency audit | Independent review a habit, not a gate; no ground-truth evaluation harness; native-binary dependence |
| Isolation & Safety | 3.3 | 4.5 | Offline-by-default sandbox, KVM and copy-on-write sandboxes; tested kill switch; sealed self-modification gates; about fifteen pre-tool-use hooks | Not proven under long unattended load; policy spread across hooks rather than one engine |
| Integration & Release | 2.4 | 4.0 | Worktree merger and release packager; self-hosted VM runners; infrastructure as code | Every merge passes interactive human approval; hosted CI largely disabled; no canary or rollback |
| Knowledge & Memory | 3.0 | 4.0 | Three ontology tiers with linter; code-graph indexes; durable session memory | Agents rarely query the ontology; separate graph and index stores; no outcome feedback |
| Governance & Evolution | 2.8 | 4.0 | About 50 numbered standards and 49 tenets; capability registry; run ledgers | Capability check reads the manifest but does not run proofs; claim drift; no measured improvement |
| Execution Substrate | 3.0 | 4.0 | High-core remote build node; disposable VM runners; hosted and local inference | Intermittent reachability; no scheduler; no failover |

*Table 2. Per-group maturity scores, targets and evidence for the assessed estate (overall 2.9).*

![Figure 12. Per-group maturity of the assessed estate against target levels.](../diagrams/out/12_assessment.svg)

### 9.3 Cross-cutting findings

Three findings cut across the groups, and each is a statement about the relation between mechanism and operation.

**Integration is the main deficit.** Components were strong in isolation but spread across many repositories. A router existed as a standalone service with its own tests, but the factory core's loop did not call it. A swarm coordinator was verified as a mechanism and never exercised on a real workload. An ontology existed and agents did not consult it. This is the characteristic pattern of an estate that grew by building parts: each part is competent, and the whole has not yet been assembled into a loop that runs. In terms of Section 3.2, it has Level 3 evidence of mechanism and Level 2 evidence of operation.

**Breadth outruns depth.** Many mechanisms were verified in tests and had no history of unattended production runs. The safety group, which scored highest at 3.3, illustrates this: a sandbox, a kill switch with tests and sealed gates all existed, but the safety envelope had never been proven under long unattended load. Safety that has not been tested at duration is a design, not a property.

**The merge gate caps the estate.** Every merge passed an interactive human approval. By the weakest mandatory gate rule, the estate is at most Level 3 regardless of the other scores. Raising Generation from 3.0 to 4.0 would not change the level of the whole. This is the sharpest result of the case and the clearest vindication of the rule: the estate's single binding constraint is not a deficiency in any capability but a policy decision about who merges.

### 9.4 The claim-versus-evidence gap

A recurrent pattern deserves separate attention because it is a pattern of the genre: the estate's documentation claimed more than its tests demonstrated. The capability registry was machine-readable and drove generated documentation, which is the right design, but the verification step checked that the manifest was well formed and did not execute the proof commands, so a capability could be listed whose proof would fail. The result was claim drift between documents and test results. In the same vein, the factory core's default verification ran against a mock model, so a passing default run established that the loop worked and said nothing about its behaviour with a real model. The remedy is to make every claim executable: a capability registry that runs its proofs in CI and fails when one fails closes the gap mechanically.

## 10 Climbing the levels

### 10.1 Measuring progress

A level is a claim about rates, so climbing needs instrumentation before it needs features. Five metrics define the factory's operating record, and the Telemetry & Ledger component should record the raw events from which they are computed. They extend, and do not replace, the delivery measures of the DORA programme [6] (change failure rate is the escape rate seen from outside), on the deployment-pipeline foundation of continuous delivery [5].

The **intervention rate** is the fraction of work items in which a human acted on a change, a gate or a failure; Level 3 may be near one, Level 4 needs it low and falling. **Mean autonomous run length** is the average span of work completed between interventions, measured in tasks, changes or hours. The **escape rate** is the fraction of merged changes later found defective, by rollback, hotfix or reported incident; it is the outcome measure of the entire verification machine. **Cost per accepted change** is total spend, including tokens, compute and human time, divided by changes that merged and stayed merged, and it matters because a factory that is autonomous and ten times more expensive than a human is not necessarily progress. The **gate false-pass rate** is the fraction of seeded known-bad changes that pass all gates; it estimates the probability that a defect survives and is the only direct measurement of oracle quality.

### 10.2 From Level 3 to Level 4

The assessment lists eight blockers to the next level. They group into five work packages, and the order below follows dependencies.

**WP1. Evidence base: independent review, evaluation harness and capability proofs.** Make independent fresh-context review a mandatory gate and not a habit, on a different model family from the generator where available. Build an evaluation harness with deterministic, regenerable ground truth and seeded known-bad cases, so that the gate false-pass rate becomes measurable. Execute capability proofs in CI so that the registry cannot claim what the tests do not show. These three address the Verification & Assurance and Governance & Evolution gaps and are prerequisites for everything that follows, because they produce the evidence on which the merge policy relies. Exit criterion: a measured false-pass rate on a seeded defect set, with review and proofs enforced by the pipeline and not by convention.

**WP2. Integrated loop: router, budgets and feedback.** Wire model routing and budgets into the main factory loop, with cost and quality outcomes fed back to routing. This is the integration deficit of Section 9.3 in its most concrete form. Exit criterion: a single run path from specification to merge in which every Planning & Orchestration component participates, with its decisions recorded in the ledger.

**WP3. Unattended run history.** Run the integrated loop unattended on a defined domain of real work, such as dependency updates, documentation, test additions or defect fixes in one service, and record the five metrics. This package produces no features; it produces the data without which no level above 3 can be claimed. It should begin as soon as WP2 yields a continuous path and run in parallel with WP1. Exit criterion: a window of run history with estimated intervention, escape and cost rates for the chosen domain.

**WP4. Policy-based merge and escalation.** Replace interactive approval with policy-based auto-merge using a risk score, in the domain where WP3 has produced evidence. A risk score might combine the change's size and blast radius (a graph query, Section 5.5), the criticality of the touched components, gate and review outcomes, the generator's historical escape rate for similar changes and the novelty of the change relative to its training distribution. Changes below a threshold merge; above it, they enter an escalation workflow, a queue that routes failures and high-risk changes to humans as exceptions, with service levels and an owner on call. The escalation path is as important as the auto-merge: a policy that can only say yes or hold has no way to fail gracefully. Exit criterion: auto-merge enabled in one domain with a measured escape rate no worse than the human baseline.

**WP5. Intake, deployment and rollback.** Automate intent intake and specification synthesis from issue trackers and briefs, with human sign-off only on exceptions flagged by the Specification Gate, and add deployment with canary release, monitoring and automatic rollback for factory output. Rollback is what makes a nonzero escape rate tolerable, so it belongs in the Level 4 package and not the Level 5 one. Exit criterion: a change deployed through canary and, in a drill, reverted automatically on a seeded regression.

### 10.3 From Level 4 to Level 5

Level 5 removes the human from the loop for a defined domain, and the work packages change character. The remaining human functions are the specification of intent, the setting of policy and the acceptance of residual risk. Three packages replace them.

**WP6. Intent from signals.** Machine derivation of specifications from charter and operating signals, such as error rates, user feedback and cost, with the Specification Gate as a self-check and a measured intent-drift detector. This is the least mature area in the field, and a factory that cannot show that its derived intents match what stakeholders would have written has no business acting on them.

**WP7. Governed self-evolution.** Enable the Self-Evolution Engine on the governed loop of Section 7.3, with a sealed constitution, held-out evaluation and measured improvement as the condition of acceptance. Exit criterion: demonstrated positive improvement on a held-out metric over several evolution cycles, with sealed components verified unchanged.

**WP8. Operations and halt.** Closed-loop operation of what the factory ships, covering monitoring, incident response and rollback without a person, with the kill switch tested at duration under realistic load and the ability to halt retained by humans as a governance right. Exit criterion: a period of unattended operation including at least one real or injected incident handled without a human.

### 10.4 A staged roadmap

Table 3 sequences the packages. The ordering reflects one rule: no stage removes a human function until the preceding stage has produced the measurement that shows the function can be replaced.

| Stage | Packages | Removes | Precondition | Gate to proceed |
|---|---|---|---|---|
| A. Evidence | WP1 | Nothing | None | Measured false-pass rate; mandatory review; executed proofs |
| B. Integration | WP2, WP3 begins | Hand-run orchestration | Stage A under way | Continuous spec-to-merge path; run history accumulating |
| C. Policy merge | WP4, WP5 | Interactive merge approval in one domain | Stage A complete; WP3 data | Escape rate at or below human baseline; rollback drill passed |
| D. Widen | WP3 extended | Approval in further domains, one at a time | Stage C stable | Per-domain evidence |
| E. Dark domain | WP6, WP7, WP8 | Human in the loop for a bounded domain | Stage D; held-out evaluation | Sustained operation with measured improvement |

*Table 3. Staged roadmap from Level 3 to a Level 5 domain.*

## 11 Reference implementation

To check that the architecture can be made concrete, the project includes a small reference implementation, `minifactory`, a standard-library-only Python package that runs a spec-to-ship loop. It is a teaching artefact: its sandbox is an isolated interpreter with a scrubbed environment, a timeout and resource limits, and it is explicitly not a security boundary. Its modules map to components by identifier: a specification gate, a planner, a test synthesizer and the test lock, a generator interface with a deterministic mock and an optional hosted-model adapter, the sandbox, the layered gates with static analysis, a budget governor and kill switch, a ledger, a release packager, and the repair loop in which the autonomy levels live.

The autonomy levels are encoded as data. Each level declares the stages at which a human must approve:

```python
class AutonomyLevel(enum.Enum):
    L1 = (1, "Assisted", frozenset({"change", "merge", "release"}))
    L2 = (2, "Delegated", frozenset({"change", "merge", "release"}))
    L3 = (3, "Supervised Pipeline", frozenset({"merge", "release"}))
    L4 = (4, "Exception-Based", frozenset({"escalation"}))
    L5 = (5, "Dark Factory", frozenset())
```

At Levels 1 and 2 the loop asks a human about every change, merge and release; at Level 3 at merge and release; at Level 4 only on escalation, when the budget is exhausted or the same gate keeps failing; at Level 5 never. The kill switch is honoured at every level. The point of the encoding is to make the weakest-mandatory-gate rule visible: the level of a run is exactly the set of stages at which the code will block on a person. The suite of 88 tests passes, covering the spec gate, planner, test lock, gates, sandbox, budget, ledger, command line and the repair loop at each level, including the behaviour of the lock when a generator tampers with a test. The implementation proves very little about the hard problems, which are oracle quality and merge policy at scale. It shows that the control structure is small, which is the more useful lesson: the machinery of a factory is a few hundred lines; the evidence that justifies trusting it is what costs.

## 12 Objections and limits

**Liability.** Someone is accountable for what ships. Removing humans from the loop does not remove them from the liability chain, and in regulated domains, such as medical devices, aviation and automotive, standards require named human approvals and traceable review. A factory can and should produce the evidence trail that supports these approvals, and the ledger is designed to. But where a regulation requires a human signature, the weakest-gate rule applies in the regulator's favour: the domain is capped at Level 3 by law, whatever the technology allows.

**Model drift.** Hosted models change under stable names, and a gate set calibrated against one version may behave differently against the next. Level claims are therefore perishable: they hold for a model configuration and must be re-established when it changes, which is a reason to pin versions, to maintain regression evaluations and to treat a model upgrade as a change that passes through the gates like any other.

**Security.** An unattended system with write access to code and deployment is an attractive target, and the attacker's path is through the inputs the agent reads. The safety envelope reduces this exposure and does not remove it. Organizations should assume that a prompt injection will eventually succeed and design for containment, which is a statement about the sandbox, the policy engine and the blast-radius of any single agent.

**Where Level 5 should not be attempted.** Not for safety-critical code whose failure injures people, unless the oracle is formal and the regulator accepts it. Not for security-critical components, such as authentication, cryptography and access control, where the oracle problem is unresolved and an escape is catastrophic. Not for the factory's own sealed constitution, which by definition changes at human speed. Not where the specification is the product, as in the early design of a new system. And not in any domain in which the organization cannot yet measure its escape rate, since an unmeasured factory has no basis for the claim.

## 13 Conclusion

The software factory is an old idea made newly practicable by cheap generation. The temptation is to read its history as a story about automation. It is a story about measurement: the factories that mattered were the ones that knew their defect and productivity rates. The dark factory is the limiting case of that tradition, and its defining problem is the same one in a sharper form. The question is not how well it generates but how well it knows, and can show, that what it generated is acceptable.

We have argued for that reading in five parts: a maturity model whose levels are earned by evidence and capped by the weakest mandatory gate; a reference architecture in which verification is the hub; a knowledge layer that makes the architecture queryable and consistent; a safety envelope and governed evolution that bound the consequences of failure; and an assessment of a real estate showing, at 2.9, what the pattern looks like in practice: strong components, a human merge gate, claims ahead of evidence. The path from there is unglamorous and specific. Build the evaluation harness. Make review mandatory. Run the loop unattended and count what happens. Replace the merge approval with a policy only when the counts say it is safe, and keep the humans where the counts say they are still needed. An organization that does this in order will find that autonomy arrives as a consequence of evidence. One that tries to skip to the end will have a fast generator and no way to know whether to trust it.

## References

1. M. A. Cusumano, *Japan's Software Factories: A Challenge to U.S. Management*. Oxford University Press, 1991.
2. J. Greenfield and K. Short, *Software Factories: Assembling Applications with Patterns, Models, Frameworks, and Tools*. Wiley, 2004.
3. P. Clements and L. Northrop, *Software Product Lines: Practices and Patterns*. Addison-Wesley, 2001.
4. SAE International, *Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles*, J3016, 2021.
5. J. Humble and D. Farley, *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation*. Addison-Wesley, 2010.
6. N. Forsgren, J. Humble and G. Kim, *Accelerate: The Science of Lean Software and DevOps*. IT Revolution Press, 2018.
7. C. E. Jimenez et al., "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?", ICLR 2024.
8. R. Aleithan et al., "SWE-Bench+: Enhanced Coding Benchmark for LLMs", arXiv:2410.06992, 2024.
9. H. Li et al., "The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous Coding Agents Are Reshaping Software Engineering", arXiv:2507.15003, 2025.
10. R. Arp, B. Smith and A. D. Spear, *Building Ontologies with Basic Formal Ontology*. MIT Press, 2015; ISO/IEC 21838-2:2021, *Top-level ontologies: Basic Formal Ontology (BFO)*.
11. M. Jensen et al., "The Common Core Ontologies", in *Proc. Formal Ontology in Information Systems (FOIS)*, 2024; arXiv:2404.17758.
12. H. Knublauch and D. Kontokostas (eds.), *Shapes Constraint Language (SHACL)*, W3C Recommendation, 2017.
13. N. Francis et al., "Cypher: An Evolving Query Language for Property Graphs", in *Proc. ACM SIGMOD*, 2018.
14. E. T. Barr, M. Harman, P. McMinn, M. Shahbaz and S. Yoo, "The Oracle Problem in Software Testing: A Survey", *IEEE Transactions on Software Engineering* 41(5), 2015.
15. L. Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023.
16. D. Manheim and S. Garrabrant, "Categorizing Variants of Goodhart's Law", arXiv:1803.04585, 2018.
17. Y. Jia and M. Harman, "An Analysis and Survey of the Development of Mutation Testing", *IEEE Transactions on Software Engineering* 37(5), 2011.
18. J. H. Saltzer and M. D. Schroeder, "The Protection of Information in Computer Systems", *Proceedings of the IEEE* 63(9), 1975.
19. D. Amodei et al., "Concrete Problems in AI Safety", arXiv:1606.06565, 2016.
20. F. P. Brooks, "No Silver Bullet: Essence and Accidents of Software Engineering", *IEEE Computer* 20(4), 1987.
