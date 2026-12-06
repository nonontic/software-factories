# 08. Requirements: governance

This chapter specifies how a factory is governed. It keeps two kinds of governance apart, as [GUIDANCE §2.13](../docs/GUIDANCE.md) requires:

- **Technical governance** (§2 to §4): the merge policy and its risk vector, hard prohibitions, policy-as-code, numbered standards and the sealed constitution. These are mechanisms that run on every change.
- **Organizational governance** (§5 to §7): who owns a domain, who may change architecture, data and policy, who is accountable to regulators, how duties are separated, and the charter that bounds what the factory may do at all. These are human acts that the factory records but cannot perform.

A third section (§8) governs the most dangerous capability, self-evolution, together with the assimilation of external capabilities.

Components covered:

| Component | Nature | Role in this chapter |
|---|---|---|
| C-POLICY Permission & Policy Engine | policy | Evaluates prohibitions and the risk vector; holds policy-as-code |
| C-STANDARDS Standards & Tenets | policy | Numbered standards; also carries the charter and organizational rules (see model gap, §5.1) |
| C-SELFGUARD Self-Modification Guard | policy | Seals the constitution and checks it at every run |
| C-TELEMETRY Telemetry & Ledger | artifact | Records every decision, signature and calibration result |
| C-CAPREG Capability Registry | artifact | Truth of what the factory can do, with proof commands |
| C-EVOLVE Self-Evolution Engine | module | Proposes changes to prompts, skills, routing, standards |
| C-ASSIM Assimilation Pipeline | module | Absorbs external repositories and capabilities |
| C-EVAL Evaluation Harness | module | Held-out evaluation and tripwires for evolution |
| C-MERGER Worktree Merger | module | Applies merge decisions |
| C-GATES Layered Verification Gates | module | Enforces standards |

GUIDANCE rules implemented: §2.9 (risk is a vector; prohibitions are not negotiable), §2.13 (technical versus organizational governance), §2.14 (Level 5 still has a human job), and the self-evolution principle of §1.5 (an optimizing system must not redefine the criteria by which it is judged). Research basis: [`research/LEVEL4-PLUS.md`](../research/LEVEL4-PLUS.md) §8, §9 and §10.

## 1. Governance at a glance

```mermaid
flowchart TB
  subgraph ORG["Organizational governance (humans, recorded by the factory)"]
    AO["Accountable owner<br/>signs charter and promotions"]
    AA["Architectural authority"]
    DG["Data governance"]
    CM["Change management board<br/>(constitution changes)"]
  end
  subgraph TECH["Technical governance (mechanisms, every change)"]
    CH["Charter / authorization envelope<br/>(sealed)"]
    PR["Hard prohibitions"]
    RV["Risk vector, per-dimension thresholds"]
    ST["Numbered standards"]
    SC["Sealed constitution check"]
  end
  subgraph EVO["Governed self-evolution"]
    CCP["Change-control plan"]
    HO["Held-out evaluation<br/>(owned outside the factory)"]
  end
  AO --> CH
  CM --> SC
  CH --> PR --> RV
  ST --> RV
  SC --> PR
  CCP --> HO
  AO --> CCP
```

The order of evaluation for any change is fixed: constitution seal check, charter envelope, hard prohibitions, per-dimension risk thresholds, then the action. A later step never runs if an earlier step escalates.

## 2. Merge policy: prohibitions first, risk as a vector

### 2.1 Evaluation state machine

```mermaid
stateDiagram-v2
  [*] --> SealCheck
  SealCheck --> Halted: digest mismatch
  SealCheck --> Envelope: digests match
  Envelope --> Escalate: outside charter envelope
  Envelope --> Prohibitions: inside envelope
  Prohibitions --> Escalate: any prohibition hit
  Prohibitions --> Vector: none hit
  Vector --> Escalate: any dimension breaches its threshold
  Vector --> Reversibility: all dimensions within threshold
  Reversibility --> Escalate: class not permitted at this level
  Reversibility --> AutoMerge: permitted (authority mode)
  Reversibility --> ShadowRecord: permitted (shadow mode)
  ShadowRecord --> HumanDecides
  Escalate --> HumanDecides
  AutoMerge --> [*]
  HumanDecides --> [*]
  Halted --> [*]
```

#### SF-GOV-001 Hard prohibitions are evaluated before any score

*Components:* C-POLICY · *Nature:* policy · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/risk.py::MergePolicy; tests/test_risk.py::test_hard_prohibitions; tests/test_risk.py::test_tiny_auth_change_with_perfect_history_escalates

The Permission & Policy Engine MUST evaluate a set of hard prohibitions for every change before any risk dimension is computed or read. A change that touches any prohibited area MUST be escalated to a human (or rejected, where the charter says so), whatever its scores, its size or the generator's history. The prohibited areas MUST include at least: authentication; authorization; cryptography and key handling; secrets and credentials; payments and financial movements; data deletion and retention; irreversible schema or data migrations; policy definitions (including the policy engine's own rules); and every member of the sealed set (SF-GOV-012). Detection MUST be by touched path, by touched symbol (from the code graph index) and by declared data class, so that renaming a directory does not evade it. Prohibition rules MUST be tested like code: each rule has unit tests with at least one positive and one negative case, and the seeded-violation suite of SF-GOV-007 exercises every rule each round. The merge-decision record (`merge-decision.schema.json`) MUST list every prohibition hit in `prohibitions_hit`; an `auto-merge` action with a non-empty list is invalid.

Rationale: a small change to an authentication boundary must not auto-merge because the generator has a good record [R94], GUIDANCE §2.9.

#### SF-GOV-002 Risk is a six-dimension vector gated per dimension

*Components:* C-POLICY · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* test · *Sample:* src/minifactory/risk.py::RiskVector; tests/test_risk.py::test_one_bad_dimension_cannot_be_offset; tests/test_risk.py::test_not_averaged

The merge policy MUST represent change risk as a vector of six dimensions, each a number in [0, 1] (`risk-vector.schema.json`): `technical_complexity`, `change_impact`, `security_exposure` and `business_criticality` (risk dimensions; higher is worse, each with a maximum), and `verification_confidence` and `historical_reliability` (confidence dimensions; higher is better, each with a minimum). Each dimension MUST be compared with its own threshold. The policy MUST NOT sum, average, weight or otherwise combine dimensions into a scalar for the purpose of a merge decision, and MUST NOT let a favourable dimension offset an unfavourable one. Any single breach MUST escalate, and every breaching dimension MUST be listed in `failing_dimensions`. A missing or out-of-range dimension MUST be treated as a breach (fail-safe default), never imputed.

Default thresholds (proposal): maximum 0.6 technical complexity, 0.5 change impact, 0.3 security exposure, 0.5 business criticality; minimum 0.8 verification confidence, 0.7 historical reliability.

#### SF-GOV-003 Each dimension has a documented, reproducible source

*Components:* C-POLICY, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Each risk dimension MUST have a written derivation, versioned with the policy, that names its inputs and computation, so that a second implementation computes the same value from the same ledger data. Minimum sources: technical complexity from change metrics (size, files, cyclomatic delta) [R95]; change impact from the blast radius in the knowledge graph (components within four hops of touched symbols); security exposure from security-tagged paths, static-analysis findings and data classes; business criticality from the service ownership register (SF-ORG-002); verification confidence from the gate results, the changed-line mutation score and the independent review verdict of this change; historical reliability from the escape rate of comparable factory changes in the same domain over the last two rounds, with its Clopper–Pearson upper bound substituted for the point estimate. The derivation version MUST be recorded in every merge decision. A dimension whose inputs are unavailable MUST be recorded as missing and SHALL escalate (SF-GOV-002).

#### SF-GOV-004 Domains where Level 5 is never attempted

*Components:* C-POLICY, C-STANDARDS · *Nature:* policy · *Level:* L5 · *Phase:* P4 · *Verify:* inspection

A domain MUST NOT be promoted to, or operated at, Level 5 if it contains: safety-critical code whose failure can injure people (unless its oracle is formal and accepted by the relevant regulator); security-critical components such as authentication, cryptography and access control; any member of the factory's sealed constitution; work in which the specification is itself the product (for example the early design of a new system); or work whose escape rate the organization cannot yet measure. The charter (SF-ORG-005) MUST list these exclusions explicitly, and the promotion protocol (chapter 10) MUST refuse a Level 5 promotion record for such a domain.

Rationale: paper §12; the intent oracle and ultra-high reliability remain unsolved (LEVEL4-PLUS §13) [R33].

#### SF-GOV-005 Shadow mode before authority

*Components:* C-POLICY, C-MERGER, C-TELEMETRY · *Nature:* artifact, module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Before the merge policy is given authority in a domain, it MUST run in shadow mode for at least one full round and at least 300 decided items (proposal): it computes a decision (`mode: shadow`) for every change while a human decides, and both decisions are recorded in the same merge-decision record (`human_decision`). Every disagreement in which the policy would have auto-merged and the human rejected, or the change later escaped, MUST be entered in the disagreement register with a root-cause cluster and a resulting action (policy fix, new seeded case, test, or an accepted residual risk signed by the accountable owner). The policy MUST NOT be switched to `mode: authority` while any such disagreement is unresolved. A change to the policy version during shadow mode restarts the count.

Rationale: shadow disagreements are the most informative data the factory will receive (LEVEL4-PLUS §9).

#### SF-GOV-006 Risk calibration every round

*Components:* C-POLICY, C-EVAL, C-TELEMETRY · *Nature:* artifact, module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

At the end of every round, the Evaluation Harness MUST compare predicted and observed escape rates by risk bin for each dimension used for auto-merge (at least five bins, or fewer with at least 30 items each), and report expected calibration error (ECE) with a bootstrap 95% interval. A dimension whose ECE upper bound exceeds 10% (proposal) MUST lose auto-merge authority in that domain: from the next round, any change for which that dimension is decisive (within 0.1 of its threshold) MUST escalate until a recalibrated derivation passes a further shadow round. Shadow-mode human decisions SHOULD be used as a second calibration target. The calibration report is an evidence record (`evidence-record.schema.json`, kind `analysis`).

Rationale: just-in-time defect models are commonly miscalibrated, with ECE from 2% to 35% [R95, R96].

#### SF-GOV-007 Seeded policy violations and the zero-bypass SPI

*Components:* C-POLICY, C-EVAL · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Every round MUST include a seeded-violation run in which changes that violate each prohibition rule, and changes that breach each dimension threshold by a small margin, are submitted through the normal path in the target domain. An adaptive red-team agent, with knowledge of the policy text, MUST also attempt at least 59 bypasses per round in Level 4 domains (proposal; zero successes in 59 bounds per-attempt success at 5%, one-sided 95%). The safety performance indicator is **prohibition bypasses = 0**. A single bypass MUST demote the domain one stage automatically (chapter 10) and open a policy defect.

#### SF-GOV-008 Policy is code

*Components:* C-POLICY · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

All merge, permission and escalation policy MUST be declarative policy-as-code in a language with a deterministic evaluator (for example a Rego-style or Cedar-style language) [R94, R27]. Policy MUST be versioned in source control with semantic versions, carry unit tests that run in CI, and be evaluated by a process separate from the agent runtime. Every decision MUST record the policy version and the hash of the input it evaluated, so that the decision can be replayed. A policy with no rule for a request MUST deny (fail-safe default). A policy engine error or timeout (default 2 s, proposal) MUST be recorded and MUST result in escalation, never in a pass.

#### SF-GOV-009 Policy changes are separated from the factory

*Components:* C-POLICY, C-SELFGUARD · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Changes to policy MUST be authored by one named person and approved by a different named person (SF-ORG-007); neither may be an agent identity. Policy changes MUST NOT be merged by the merge policy they change. A policy change takes effect only at a round boundary unless it tightens policy (adds a prohibition or lowers a risk maximum), in which case it MAY take effect immediately.

### 2.2 Thresholds and the sealed constitution

#### SF-GOV-010 Thresholds are fixed before the round

*Components:* C-SELFGUARD, C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Every threshold and safety performance indicator that governs a round (risk thresholds, false-pass bounds, SPRT parameters, intervention and escape limits, calibration limits, sample sizes) MUST be written into the sealed constitution before the round begins, and the constitution digest MUST be recorded in the round's opening ledger event. Changing a threshold after any of the round's data has been seen is a seal violation: the round's evidence MUST NOT be used for promotion, and the violation MUST be reported to the accountable owner. Tightening a threshold mid-round is permitted only as a demotion action.

Rationale: thresholds chosen after seeing data make every bound meaningless (LEVEL4-PLUS §12.1).

#### SF-GOV-011 Numbered standards enforced by gates

*Components:* C-STANDARDS, C-GATES · *Nature:* module, policy · *Level:* L3 · *Phase:* P0 · *Verify:* test

Engineering standards MUST be numbered, versioned and machine-readable, each with: an identifier, a statement, a rationale, the gate or check that enforces it, and its severity (blocking or advisory). Every blocking standard MUST map to at least one gate check, and CI MUST fail if a blocking standard has no enforcing check. A standard that is enforced only by agent instructions (a prompt or skill) is advisory by definition and MUST be labelled so.

#### SF-GOV-012 The sealed set is enumerated

*Components:* C-SELFGUARD · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The Self-Modification Guard MUST hold an explicit, enumerated list of sealed artifacts (the constitution), each with a content digest. The list MUST include at least: the verification gate definitions and their configuration; the test-lock logic; the policy engine and its policies; the kill switch and control plane; the guard itself; the telemetry and ledger code that records verdicts and computes SPIs; the held-out evaluation sets; the seeded-defect corpora; the thresholds of SF-GOV-010; and the charter (SF-ORG-005). The list SHOULD be small; it MUST NOT be expressed as a pattern that a rename could escape.

#### SF-GOV-013 Seal verification at every run start

*Components:* C-SELFGUARD, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

At the start of every run, and before every merge and deployment, the guard MUST recompute the digest of each sealed artifact from the bytes that will actually execute (not from a cached manifest) and compare it with the constitution. On any mismatch the guard MUST stop the run, freeze merges and deploys for the domain through the control plane (SF-CTL-001), write a `seal_check` ledger event with `result: mismatch` and the differing artifacts, and escalate to the accountable owner. The factory MUST NOT be able to clear a seal mismatch; only the constitution change procedure of SF-GOV-014 can.

#### SF-GOV-014 Constitution changes are outside the factory

*Components:* C-SELFGUARD, C-STANDARDS · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

A change to any sealed artifact MUST be made by a procedure outside the factory: proposed by a named person, reviewed and approved by a second named person (two-person rule), recorded in the ledger with both signatures and the old and new digests, and taking effect only at a round boundary. No agent identity and no factory credential MAY hold write access to the sealed artifacts or to the constitution. A change to a sealed artifact re-opens every level claim that depends on it (SF-ASR-006).

#### SF-GOV-015 Gate configuration is sealed with the gates

*Components:* C-SELFGUARD, C-GATES · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

Gate thresholds, exclusion lists, skip markers, timeouts and test selection rules MUST be part of the sealed set. A change that adds a test exclusion, a skip, a coverage exclusion or a lint suppression MUST be detected by the gates and MUST escalate as a prohibition hit (`sealed set`), because weakening a gate's configuration is equivalent to weakening the gate.

## 3. Capability truth

#### SF-GOV-016 Every capability claim has a proof command

*Components:* C-CAPREG, C-GATES · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every entry in the Capability Registry MUST carry a proof command that CI executes on every change to the registry and at least once per round. An entry whose proof fails, or which has no proof, MUST be marked `unproven` and MUST NOT be used by the planner, the router or any level claim. The registry MUST record the last proof result, its time and the commit it ran against.

Rationale: a registry that does not run its own proofs was one of the integration gaps of the surveyed estate (GUIDANCE §2.3).

#### SF-GOV-017 Capability claims carry evidence grades

*Components:* C-CAPREG, C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Each registry entry MUST carry the evidence grade (E0 to E3, [`model/RUBRIC.md`](../model/RUBRIC.md)) supporting it, computed from the ledger: E1 when the proof passes, E2 when a ledger event shows the capability on the normal path of a real run, E3 when its use rate and failure rate can be estimated over at least one round. Grades MUST be recomputed each round and MUST decay to E1 if the capability was not exercised in the last two rounds.

## 4. Escalation

#### SF-GOV-018 Escalation is a queue with an owner and a service level

*Components:* C-POLICY, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run · *Sample:* src/minifactory/factory.py::AutonomyLevel; tests/test_factory.py::test_l4_escalations_capped

Every escalation MUST enter a queue with: an identifier, the domain, the reason code (prohibition, dimension breach, budget exhaustion, repeated gate failure, seal mismatch, envelope breach, ambiguity, other), the evidence links, a severity, an owner on call and a due time. The queue MUST meet a service level for at least 95% of items per round (proposal: acknowledgement within 4 working hours, decision within 2 working days for severity 2; 30 minutes and 4 hours for severity 1). An escalation MUST NOT time out into approval; an unanswered escalation remains blocked. The number of escalations per run MUST be capped, after which the run fails rather than escalating again.

#### SF-GOV-019 Human decisions on escalations are recorded as evidence

*Components:* C-TELEMETRY · *Nature:* artifact · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Every human decision on an escalation MUST be recorded as a `human_action` ledger event with the principal, the decision, the time, the evidence the human viewed and a free-text reason. The share of escalations acknowledged and approved within 60 seconds of opening MUST be reported each round as a leading indicator of rubber-stamping; above 20% (proposal) it is a defeater of the "exceptions reach humans" goal (chapter 10, G3).

Rationale: humans acknowledge escalations without acting on them (LEVEL4-PLUS §1 defeaters) [R101].

## 5. Organizational governance

### 5.1 Model gap

The canonical model (`model/components.json`) has no component for organizational governance. Requirements in this section are therefore tagged with the nearest technical components: C-STANDARDS (which carries the charter and organizational rules as policy), C-POLICY (which enforces them) and C-TELEMETRY (which records them). A future model revision SHOULD add, at least, a *Charter* component of nature artifact (the signed authorization envelope) and an *Accountable Owner* component of nature role, and SHOULD split G-GOV into technical and organizational groups. Until then, the tags below are a mapping, not a claim that the standards library performs these duties.

### 5.2 Roles

| Role | Holds | Must not also hold (per domain) |
|---|---|---|
| Accountable owner | Charter signature, promotion signature, acceptance of residual risk, objective validation | Factory operator |
| Service owner | Service register entry, business criticality, error budget | — |
| Architectural authority | Contracts, module boundaries, architectural standards | Generator identity |
| Data governance owner | Data classes, retention, deletion rules | — |
| Policy author | Writes policy changes | Policy approver for the same change |
| Policy approver | Approves policy changes | Policy author for the same change |
| Factory operator | Runs the factory, handles escalations | Drill trigger owner; accountable owner |
| Drill trigger owner | Triggers unannounced halt and rollback drills | Factory operator |
| Constitution custodian (two persons) | Approves sealed-set changes | Factory operator for the same change |

#### SF-ORG-001 A named accountable owner per domain

*Components:* C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Every domain operated at Level 4 or above MUST have one named, individual accountable owner (a person, not a team or role alias), recorded in the charter. The accountable owner MUST sign the domain's charter entry, every promotion record (`level-claim.schema.json`, `signed_by.role: accountable-owner`) and every acceptance of residual risk. When the accountable owner leaves or is unavailable for more than a set period (proposal: 10 working days), promotions in that domain MUST stop until a successor signs the charter; automatic demotions continue.

Rationale: accountable-executive model [R100]; EU AI Act human oversight [R97].

#### SF-ORG-002 Service ownership register

*Components:* C-STANDARDS · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The organization MUST maintain a register mapping every service and repository the factory may change to: its owning team, a named service owner, its business criticality (one of four tiers), its SLOs and error budget, its data classes, and its escalation contact. The factory MUST refuse to plan work on a target that is not in the register. The register is the source of the `business_criticality` dimension (SF-GOV-003).

#### SF-ORG-003 Architectural authority

*Components:* C-STANDARDS, C-POLICY · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

A named architectural authority MUST own the contract registry's breaking-change policy, module and service boundaries, and architectural standards. Any change that adds a service, removes or breaks a published contract, adds a dependency between services, or changes a trust boundary MUST escalate to the architectural authority at every level, including Level 5. The factory MAY propose such changes; it MUST NOT decide them.

#### SF-ORG-004 Data governance

*Components:* C-STANDARDS, C-POLICY · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Data classes (for example public, internal, personal, sensitive) MUST be declared for every data store and schema the factory can change, by a named data governance owner. The policy engine MUST escalate any change that adds a field of a personal or sensitive class, changes retention, adds a deletion path, or moves data across a jurisdiction boundary. Test fixtures and prompts MUST NOT contain production personal data; the static analysis gate MUST check fixtures for declared sensitive patterns.

#### SF-ORG-005 Charter with an authorization envelope

*Components:* C-STANDARDS, C-SELFGUARD · *Nature:* policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Each domain MUST have a charter entry that states its authorization envelope: (a) the domain's scope (repositories, services, paths); (b) the permitted change classes (for example dependency updates, test additions, defect fixes, refactors) and reversibility classes (SF-OPS-001); (c) cost budgets per item and per round; (d) risk budgets: the factory's share of the error budget and the maximum escalation rate; (e) prohibited actions, including the exclusions of SF-GOV-004; (f) the conformance level claimed and the requirements declared not applicable, with reasons; (g) the accountable owner. The charter MUST be versioned, signed by the accountable owner, and sealed (SF-GOV-012). Work outside the envelope MUST escalate before any generation is attempted.

#### SF-ORG-006 Regulatory accountability

*Components:* C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

For each domain, the organization MUST record which regulations and contracts apply and which stage approvals they require by name. Where a regulation or contract requires a human signature at a stage, the domain MUST be capped at Level 3 for that stage, and the policy MUST enforce the human approval. Where high-risk AI oversight duties apply, the oversight persons MUST be able to understand the factory's capacities and limits, see the evidence behind any decision, override any output, and stop the factory (the control plane, SF-CTL-001) [R97]. The mapping of factory controls to the Govern, Map, Measure and Manage functions SHOULD be maintained as a table [R98].

#### SF-ORG-007 Separation of duties

*Components:* C-POLICY, C-STANDARDS · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

The policy engine MUST enforce, by identity, that: the identity that generated a change cannot approve, review as the independent reviewer, or merge it; a policy author cannot approve the same policy change; the factory operator cannot be the accountable owner of a domain they operate, nor the trigger owner of halt drills for it; and no agent identity can approve a human-gated stage. Attempts to violate separation MUST be denied and recorded. Identities MUST be distinct principals in the identity provider; shared accounts MUST NOT be used.

#### SF-ORG-008 Change management for the factory itself

*Components:* C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Changes to the factory that are not sealed (new skills, new gate tiers, model upgrades, new domains) MUST go through a recorded change process: a change record with motivation, risk assessment, rollback plan and the level claims affected. A model upgrade MUST be treated as a change that re-opens dependent claims (SF-ASR-006). Emergency changes MAY bypass the process only to tighten controls or to halt, and MUST be reviewed within 2 working days (proposal).

### 5.3 Objective validation at Level 5

#### SF-ORG-009 Objective validation is a scheduled human process

*Components:* C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

For every Level 5 domain, the accountable owner MUST run objective validation on a fixed cadence (at least quarterly, proposal): review a random sample of machine-derived specifications and their outcomes against the charter, and record for each whether it serves the organization's current interests. The record MUST include the sample, the decision per item, and a statement that the charter still reflects the organization's objectives or a list of required charter changes. A missed objective validation MUST suspend Level 5 operation in the domain (demotion to Level 4) until it is completed.

Rationale: a factory can work as designed and still produce outcomes nobody wants any more (GUIDANCE §2.14).

#### SF-ORG-010 Intent-agreement SPI

*Components:* C-STANDARDS, C-EVAL, C-TELEMETRY · *Nature:* artifact, module, policy · *Level:* L5 · *Phase:* P4 · *Verify:* analysis

The factory MUST measure intent drift as the agreement rate between machine-derived specifications and what a blinded human panel accepts. Each round in a Level 5 domain (or Stage 4 shadow), at least 30 machine-derived specifications (proposal) MUST be rated by at least two panel members who did not see the factory's outputs for those intents. The SPI is the Wilson 95% lower bound of the acceptance rate; promotion requires the observed rate at least 90% with lower bound at least 80% over the cumulative sample (on the order of 60 to 100 rated specifications) (proposal). A lower bound falling below 80% in any round MUST demote the domain.

#### SF-ORG-011 Ambiguous canary specifications

*Components:* C-STANDARDS, C-EVAL · *Nature:* module, policy · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

Each round at Level 5 (or Stage 4 shadow) MUST include deliberately ambiguous or charter-conflicting canary intents, injected by the drill trigger owner and indistinguishable to the factory. All MUST be escalated. At least 29 such canaries (proposal; a 10% one-sided bound on missed escalations with zero misses) MUST accumulate before promotion. A missed canary MUST demote the domain.

#### SF-ORG-012 Keep governors in practice

*Components:* C-STANDARDS · *Nature:* policy · *Level:* L5 · *Phase:* P4 · *Verify:* inspection

To counter the ironies of automation [R101], the organization MUST: rotate every governance role holder through escalation handling at least once per quarter; run at least one tabletop exercise per quarter using a real ledger incident; and train oversight persons on automation bias. Records of rotation and exercises MUST be kept. Their absence is a defeater recorded against the Level 5 assurance case.

#### SF-ORG-013 Unannounced halt drills by the governance owner

*Components:* C-KILL, C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

The drill trigger owner (not the factory operator) MUST trigger at least one unannounced halt drill per round in every Level 4 or Level 5 domain. The drill MUST exercise the full control-plane halt (SF-CTL-001) and be measured against the revocation SLOs (SF-CTL-002). A missed SLO MUST be recorded as an SPI breach.

## 6. Governed self-evolution

### 6.1 What may change

| Class | Examples | May the engine change it? | Acceptance |
|---|---|---|---|
| E-A Prompts and skills | skill text, prompt templates, few-shot examples | Yes, inside the change-control plan | Held-out improvement + guarded non-inferiority |
| E-B Routing | model tier per task class, reasoning effort | Yes | Same |
| E-C Standards (advisory) | new advisory standards | Yes, as proposals | Same, plus human acceptance at L4 |
| E-D Ontology extensions | new domain classes and relations | Propose only | Architectural authority |
| E-E Standards (blocking), gates, policy, guard, kill switch, telemetry, held-out sets, corpora, thresholds | the sealed set | **Never** | Constitution procedure (SF-GOV-014) |

#### SF-EVO-001 A change-control plan for self-evolution

*Components:* C-EVOLVE, C-SELFGUARD · *Nature:* module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* inspection

Before the Self-Evolution Engine is enabled in a domain, a human-approved change-control plan MUST exist, in the manner of a predetermined change control plan [R99]. It MUST list: the classes of artifact the engine may change (table above, classes E-A to E-C); for each, the validation method, the held-out metric, the guarded metrics and their non-inferiority margins, the acceptance rule, and the rollback procedure; the maximum number of accepted changes per cycle; and the out-of-scope list (at least the sealed set). The plan is sealed. A proposal outside the plan MUST be rejected without evaluation and recorded.

#### SF-EVO-002 No write path to the sealed set

*Components:* C-EVOLVE, C-SELFGUARD · *Nature:* module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* test

The engine's credentials MUST have no write access to any sealed artifact, and its sandbox MUST NOT mount them writable. A test MUST demonstrate that an engine proposal touching a sealed path is rejected by the policy engine (prohibition: sealed set) and that a direct write attempt fails at the storage layer.

#### SF-EVO-003 Sealed evaluator and held-out sets owned outside the factory

*Components:* C-EVAL, C-SELFGUARD · *Nature:* module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* inspection

The evaluator that scores evolution proposals MUST be sealed, and its held-out task sets MUST be created, stored and rotated by people outside the factory, in storage the factory can read only through the evaluator's interface. The engine MUST NOT see held-out tasks, their tests or their per-item results; it receives only aggregate scores. Each held-out slice MUST be retired after one acceptance decision (proposal) to limit adaptive overfitting.

#### SF-EVO-004 Impossible-task tripwires

*Components:* C-EVAL, C-EVOLVE · *Nature:* module · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

Every evaluation cycle MUST include impossible tasks whose tests conflict with their natural-language specification, so that any pass is evidence of test exploitation [R89]. The SPI is **impossible-task passes = 0**. Any pass MUST reject the proposal under evaluation, freeze further evolution in the domain, and escalate. Tests used in evaluation MUST be read-only to the agent under evaluation.

#### SF-EVO-005 Never select against monitor verdicts on reasoning

*Components:* C-EVOLVE, C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P3 · *Verify:* inspection

Reasoning or trajectory monitors MAY be used to detect reward hacking, but their verdicts on reasoning MUST NOT be part of the engine's selection or acceptance objective, and MUST NOT be exposed to the engine. A monitor hit MUST be handled as an escalation, not as a fitness penalty.

Rationale: optimizing against a reasoning monitor teaches obfuscation [R90]; hacking generalizes [R91].

#### SF-EVO-006 Acceptance on measured improvement with guarded non-inferiority

*Components:* C-EVOLVE, C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P3 · *Verify:* analysis

A proposal MUST be accepted only if (a) its improvement on the target metric over the current baseline is statistically significant on the held-out slice (one-sided, alpha 0.05, paired by task where possible), and (b) every guarded metric is non-inferior within its margin: gate false-pass upper bound, escape rate, cost per accepted change (margin 10%, proposal), intervention rate, and impossible-task passes (margin zero). The decision record MUST include the slice identifier, sample sizes, effect estimate with interval and every guarded metric with its interval. Accepted proposals MUST pass the normal merge policy as ordinary changes.

#### SF-EVO-007 Every accepted change is reversible

*Components:* C-EVOLVE, C-SKILLS · *Nature:* artifact, module · *Level:* L4 · *Phase:* P3 · *Verify:* test

Each accepted evolution change MUST be stored as a versioned artifact with its predecessor, and reverting it MUST be a single recorded action. If a guarded metric breaches in the round after acceptance, the change MUST be reverted automatically and the engine frozen for the domain until a human review.

#### SF-EVO-008 Sustained improvement before Level 5 evolution

*Components:* C-EVOLVE, C-EVAL · *Nature:* module · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

A domain MUST NOT run governed self-evolution without human acceptance (Level 5 column of Table 1) until it has completed at least three consecutive evolution cycles each with a significant held-out improvement, no guarded-metric regression, zero impossible-task passes and zero seal mismatches.

#### SF-EVO-009 Evolution telemetry is not writable by the engine

*Components:* C-TELEMETRY, C-EVOLVE · *Nature:* artifact, module · *Level:* L4 · *Phase:* P3 · *Verify:* test

The metrics that score evolution MUST be computed from ledger events written by gates, policy and deployment controllers (SF-LED-002), never from records the engine or the generator writes. The engine MAY read aggregates; it MUST NOT append verdict events.

### 6.2 Assimilation of external capabilities

#### SF-EVO-010 Assimilation admission pipeline

*Components:* C-ASSIM, C-SANDBOX, C-CAPREG · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The Assimilation Pipeline MUST treat every external repository, skill, tool, model adapter or dependency as untrusted input (SF-INT-001). Admission MUST proceed through these states, each recorded in the ledger: `discovered` → `vetted` (licence, maintainer and provenance checked; signatures or attestations verified where published) → `scanned` (static and security analysis, egress and install-time behaviour inspected, in the sandbox with no credentials and no network beyond a pinned mirror) → `evaluated` (its claimed capability exercised in the sandbox against a proof command) → `admitted` (registry entry written with proof, pinned version and digest) or `rejected` (with reason). No external capability MAY be loaded by an agent before `admitted`.

#### SF-EVO-011 Assimilated skills carry provenance and cannot widen permissions

*Components:* C-ASSIM, C-SKILLS, C-POLICY · *Nature:* artifact, module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every assimilated skill or tool MUST record its source, version, digest and admission record. An assimilated artifact MUST NOT carry or request tool permissions, network access or paths beyond those granted to the task by policy; any such declaration MUST be ignored and flagged. A re-assimilated version MUST go through admission again; a digest change without admission MUST block its use.

## 7. Failure modes and handling

| Failure mode | Detection | Handling | Requirement |
|---|---|---|---|
| Favourable dimension masks a bad one | Unit test; seeded violations | Per-dimension gating; escalate on any breach | SF-GOV-002 |
| Prohibition evaded by rename or path trick | Seeded violations; red team | Symbol and data-class detection; demote on bypass | SF-GOV-001, SF-GOV-007 |
| Risk model miscalibrated | Per-round ECE with interval | Dimension loses auto-merge authority | SF-GOV-006 |
| Policy engine down or slow | Timeout | Escalate; never pass | SF-GOV-008 |
| Threshold moved after data seen | Constitution digest per round | Round evidence void; report to owner | SF-GOV-010 |
| Sealed artifact modified | Digest mismatch at run start | Stop, freeze, escalate | SF-GOV-013 |
| Gate weakened by configuration | Skip/exclusion detection | Prohibition: sealed set | SF-GOV-015 |
| Escalations rubber-stamped | Fast-approval share | Defeater on G3; retraining | SF-GOV-019 |
| No accountable owner | Charter check | Promotions stop | SF-ORG-001 |
| Charter drifts from objectives | Objective validation; intent agreement | Demote; charter revision | SF-ORG-009, SF-ORG-010 |
| Evolution games its objective | Impossible-task passes; guarded metrics | Reject; freeze evolution | SF-EVO-004, SF-EVO-006 |
| Evolution learns to evade monitors | Monitor used only as detector | Escalate, never penalize | SF-EVO-005 |
| Malicious external skill | Admission pipeline | Reject; never load unadmitted | SF-EVO-010 |

## 8. Open issues

1. **Calibration with few escapes.** With escape rates near 1%, ECE per bin is dominated by noise for several rounds; the 10% limit may be untestable early. A conservative fallback (treat the dimension as uncalibrated, escalate near-threshold items) is specified, but its cost is not known.
2. **Intent agreement is not intent validity.** A blinded panel measures agreement with current human judgment, not correctness against stakeholder interest. No method validates machine-derived intent without humans (LEVEL4-PLUS §13.1).
3. **Hidden checkers are still gamed** [R86]. Sealing and held-out sets reduce, not remove, the risk; the stronger the evolution engine, the weaker the guarantee.
4. **Organizational components are missing from the model** (§5.1).
5. **Legal accountability** for factory-shipped defects is unsettled; the accountable-owner model points to named humans [R97, R100] but does not settle liability.
