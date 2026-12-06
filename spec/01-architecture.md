# 01. Architecture

This chapter fixes the architectural vocabulary that the requirement chapters use: what kind of thing each component is, which components a minimum viable factory needs, how components are grouped into deployable units, where the trust boundaries lie, and how technical governance is kept apart from organizational governance. It implements [GUIDANCE §2.4](../docs/GUIDANCE.md) (say what kind of thing each component is), §2.13 (separate technical from organizational governance) and §2.11 (write the threat model down; the boundaries here are the ones chapter 05 analyses).

## 1. Components are not services

The reference architecture has 39 components in nine groups ([`model/components.json`](../model/components.json)). Thirty-nine names read like thirty-nine services. They are not. Each component carries a `nature`:

| Nature | Count | Meaning | Components |
|---|---|---|---|
| service | 8 | Independently deployable runtime with its own lifecycle | C-ORCH Swarm Orchestrator; C-AGENT Agent Runtime; C-SANDBOX Execution Sandbox; C-CI CI Runners; C-KG Knowledge Graph; C-BUILDNODE Remote Build Node; C-VMRUN Ephemeral VM Runners; C-MODELHOST Model Hosts |
| module | 18 | Code inside a service or library; not deployed alone | C-INTAKE; C-SPECGATE; C-PLANNER; C-ROUTER; C-BUDGET; C-LLM; C-CODEGEN; C-TESTSYN; C-GATES; C-STATIC; C-EVAL; C-MERGER; C-PACKAGER; C-DOCSYNC; C-DEPLOY; C-CODEIDX; C-EVOLVE; C-ASSIM |
| artifact | 7 | A record or data object with an integrity mechanism | C-CONTRACT Contract & Schema Registry; C-SKILLS Skill Library; C-TESTLOCK Test Lock Manifest; C-ONTO Ontology Stack; C-MEMORY Session Memory & Handoff; C-CAPREG Capability Registry; C-TELEMETRY Telemetry & Ledger |
| policy | 4 | Declarative rule or governance mechanism enforced by others | C-KILL Kill Switch; C-SELFGUARD Self-Modification Guard; C-POLICY Permission & Policy Engine; C-STANDARDS Standards & Tenets |
| role | 2 | A responsibility filled by a human or an agent | C-REVIEW Independent Review Agents; C-WORKSTN Developer Workstation |

Consequences for builders:

- **Services** need deployment, health checks, capacity and failover (SF-ARC-007 to SF-ARC-010).
- **Modules** need a host service, a version and a test suite; they are deployed with their host.
- **Artifacts** need an integrity mechanism (digest, signature, hash chain) and a schema; most of them are defined in [`schemas/`](schemas/) and chapter 09.
- **Policies** need an enforcement point that is *not* the component being constrained, a version, tests and seeded violations (chapter 08).
- **Roles** need a principal (human or agent identity), a separation-of-duties rule and a record of who filled them when.

Two things the factory needs have no component in the model, and this specification names them as **model gaps** rather than inventing identifiers: (1) a *ledger append endpoint*, the process that accepts events for C-TELEMETRY and chains and signs them; requirements tag it as C-TELEMETRY; (2) the *organizational governance* roles and records (charter, accountable owner, objective validation); requirements tag them as C-STANDARDS and C-POLICY (chapter 08 §5.1 proposes future components).

## 2. Stages, components and the weakest-gate rule

The six mandatory stages (paper Table 1) are realized by components as follows. A stage's human role at a given level is what the requirement chapters constrain.

| Stage | Components | Human role at L3 | L4 | L5 |
|---|---|---|---|---|
| Intent and specification | C-INTAKE, C-SPECGATE, C-CONTRACT | writes; machine checks ambiguity | signs off exceptions | none; charter-derived |
| Planning | C-PLANNER, C-ORCH, C-ROUTER, C-BUDGET | approves plan | none (budgeted) | none |
| Generation | C-AGENT, C-LLM, C-SKILLS, C-CODEGEN | none in the inner loop | none | none |
| Verification | C-TESTSYN, C-TESTLOCK, C-GATES, C-STATIC, C-REVIEW, C-EVAL | reads results | none; review mandatory | none; gate audit |
| Merge | C-MERGER, C-POLICY (merge policy) | approves | escalations only | none |
| Release and deployment | C-CI, C-PACKAGER, C-DOCSYNC, C-DEPLOY | approves | escalations only (canary, auto-rollback) | none |
| Learning and evolution (L5 only) | C-TELEMETRY, C-EVOLVE, C-SELFGUARD, C-ASSIM | curates | accepts proposals | governed; can halt |

#### SF-ARC-001 Level as data: approval stages

*Components:* C-ORCH, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/factory.py::AutonomyLevel; tests/test_factory.py::test_levels_enum; tests/test_factory.py::test_l5_never_asks_human

The factory MUST represent, per domain, the set of stages at which normal operation blocks on a human, as versioned policy data (not code paths). The orchestrator MUST consult this data at every stage transition, and the domain's reported operational level MUST be computed from it as the minimum over mandatory stages, together with the names of the limiting stages. A stage that may be performed autonomously but is not wired into the normal path MUST be reported at the lower level.

#### SF-ARC-002 Verification is a hub

*Components:* C-AGENT, C-GATES, C-KG, C-MERGER · *Nature:* module, service · *Level:* L3 · *Phase:* P0 · *Verify:* analysis

The deployed component graph MUST contain no path from C-AGENT (or any generator) to C-MERGER, C-CI, C-PACKAGER or C-DEPLOY that does not traverse C-GATES. The check MUST be a versioned graph query over the deployed configuration (not the paper's model only), run on every change to deployment configuration, and its result recorded as evidence. See also SF-REL-001.

#### SF-ARC-003 Deployment manifest maps units to components

*Components:* C-CAPREG, C-KG, C-ONTO · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Each factory deployment MUST have a machine-readable deployment manifest listing every deployable unit, the component IDs it hosts, their natures, versions and digests. A check MUST fail if any component of the minimum viable factory (§3) is unhosted, if a module is listed without a host service, or if the manifest names a component ID absent from the canonical model. The manifest MUST be loadable into the knowledge graph so that SF-ARC-002 and blast-radius queries run against what is deployed.

## 3. Minimum viable factory

The minimum viable factory (MVF) is the smallest configuration that runs a gated spec-to-merge path on real work and records it. It is the target of build phase P0 (chapter 12). It has four deployable services, nine modules, four artifacts, three policies and two roles; everything else is added later.

| Unit | Nature | Hosts | Purpose in the MVF |
|---|---|---|---|
| Factory controller | service (C-ORCH) | C-INTAKE, C-SPECGATE, C-PLANNER, C-BUDGET, C-TESTSYN, C-LLM | Runs the loop: intake, spec gate, plan, test synthesis, dispatch, budgets |
| Agent runtime | service (C-AGENT) | C-SKILLS (read-only), C-CODEGEN | Generates inside the sandbox |
| Execution sandbox | service (C-SANDBOX) on C-VMRUN or C-BUILDNODE | generated code and tests | Offline-by-default execution |
| CI and gate runner | service (C-CI) on C-VMRUN | C-GATES, C-STATIC, C-MERGER | Runs gates outside the generator's sandbox, merges on approval |
| Ledger | artifact (C-TELEMETRY) behind an append endpoint | — | Append-only, hash-chained run record |
| Test lock | artifact (C-TESTLOCK) | — | Signed manifest of oracle tests |
| Contracts | artifact (C-CONTRACT) | — | Versioned interfaces the spec references |
| Standards | policy (C-STANDARDS) | — | What the gates enforce |
| Policy engine | policy (C-POLICY) | — | Tool permissions, path and command rules |
| Kill switch | policy (C-KILL) as a minimal control plane | — | Halt, credential revocation, merge freeze |
| Approver | role (human) | — | Approves spec, merge, release at L3 |
| Reviewer | role (C-REVIEW) | — | Fresh-context review; advisory at L3 |

Not in the MVF: Model Router (a fixed tier suffices), Knowledge Graph and Code Graph Index (file search suffices at first), Ontology Stack (the canonical model and schemas suffice), Self-Evolution Engine and Assimilation Pipeline (human curation), Deployment & Operations beyond a manual release, Evaluation Harness beyond the seeded-defect harness. The reference implementation in [`sample/`](../sample/) is a single-process teaching version of roughly this set (E1 only).

#### SF-ARC-004 Minimum viable factory composition

*Components:* C-AGENT, C-CI, C-GATES, C-KILL, C-ORCH, C-PLANNER, C-POLICY, C-SANDBOX, C-SPECGATE, C-TELEMETRY, C-TESTLOCK, C-TESTSYN · *Nature:* artifact, module, policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* demonstration-run · *Sample:* src/minifactory/factory.py::Factory; tests/test_factory.py::test_all_examples_ship

A factory claiming any conformance class MUST deploy at least the MVF units of §3 and MUST demonstrate, on real work in at least one domain, a continuous recorded path intent → specification (gate) → plan → tests synthesized and locked → generation in sandbox → gates outside the sandbox → human-approved merge, with every step a ledger event. A path with a manual hand-off between steps (copying files, re-running a command by hand) does not meet this requirement.

#### SF-ARC-005 Deterministic whole-factory test mode

*Components:* C-LLM, C-ORCH · *Nature:* module, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_factory.py::test_happy_path_each_level

The factory MUST be runnable end to end with a deterministic mock model provider and an injected clock, so that the control structure (levels, escalation, budget exhaustion, kill switch, lock tampering) is covered by automated tests that need no network and no model. Ledger output in this mode MUST be byte-identical across runs with the same inputs.

## 4. Deployment views

Three reference views cover most adopters. They differ in scale, not in requirements.

**View A, single node (MVF, phase P0–P1).** One host runs the factory controller and the ledger endpoint; sandboxes and CI runners are disposable VMs on the same or one build node; one hosted model provider. Suitable for one team, one domain. Single points of failure are accepted and recorded as residual doubt; L4 is not claimable in this view (SF-ARC-008).

**View B, team factory (L3–L4, phases P1–P3).** Factory controller replicated active/passive; ledger endpoint separate from the controller, with external checkpoint anchoring; CI on an ephemeral runner pool; sandboxes on a pool of build nodes with a queue; at least two model providers or a documented degraded mode; deploy controller is the organization's existing progressive-delivery system, which verifies provenance independently; identity provider issues all credentials.

**View C, estate (several domains and factories, L4–L5, phases P3–P5).** One control plane and identity provider for all factories; per-domain ledgers streams with a shared external anchor; a governance zone (charter, constitution, held-out sets, seeded corpora) owned and hosted outside every factory's write path; evaluation and red-team run from a separate account.

```mermaid
flowchart LR
  subgraph GZ[Governance zone - owned by humans, outside factory write path]
    CH[Charter and constitution]:::art
    HO[Held-out sets and seeded corpora]:::art
  end
  subgraph CZ[Control zone]
    IDP[Identity provider]
    CP[Control plane: terminate, revoke, freeze, rollback]
  end
  subgraph FZ[Factory zone]
    ORCH[Factory controller C-ORCH]
    LED[Ledger endpoint C-TELEMETRY]:::art
    KG[Knowledge graph C-KG]
  end
  subgraph GEN[Generator zone - untrusted output]
    AG[Agent runtime C-AGENT]
    SB[Sandbox C-SANDBOX]
  end
  subgraph VZ[Verification zone]
    CI[CI and gates C-CI, C-GATES]
    EV[Evaluation harness C-EVAL]
  end
  subgraph RZ[Release zone]
    REG[Artifact registry]
    DEP[Deploy controller C-DEPLOY]
  end
  MH[Model hosts C-MODELHOST]
  ORCH --> AG --> SB
  AG -.->|submits change| CI
  CI --> LED
  CI --> REG --> DEP
  AG -->|calls| MH
  CP -.->|revokes| IDP
  CP -.->|freezes| CI
  CP -.->|freezes, rolls back| DEP
  CH -.->|sealed digests| CI
  HO -.->|read by| EV
  classDef art fill:#f5f5f5,stroke:#888
```

*Figure 01-1. Zones of a View B/C deployment. Dashed edges are control or read-only.*

#### SF-ARC-006 Zone separation of privileges

*Components:* C-AGENT, C-CI, C-DEPLOY, C-ORCH, C-SANDBOX, C-TELEMETRY · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The deployment MUST place generator (C-AGENT, C-SANDBOX), verification (C-CI, C-GATES, C-EVAL), release (C-DEPLOY, artifact registry), control (control plane, identity provider) and governance (charter, constitution, held-out data) in distinct zones with distinct credentials. No identity usable from the generator zone MAY write to the ledger as a verdict writer, merge to a protected branch, publish to the artifact registry or call the deploy controller. The orchestrator MUST NOT hold deploy credentials. An inspection checklist listing each zone's identities and their permissions MUST be re-run on every change to identity or deployment configuration.

#### SF-ARC-007 No interactive host on the unattended path

*Components:* C-ORCH, C-WORKSTN · *Nature:* role, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

At L4 and above, no step of a domain's normal path MAY depend on a developer workstation, an interactive session, a person's local credentials or a manually started process. Workstations MAY host supervised sessions, local models and escalation handling. The deployment manifest MUST show that every unit on the normal path runs on managed substrate (C-BUILDNODE, C-VMRUN, C-MODELHOST or equivalent).

#### SF-ARC-008 No single point of failure at L4

*Components:* C-BUILDNODE, C-MODELHOST, C-ORCH, C-VMRUN · *Nature:* service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

At L4 and above, loss of any one build node, runner pool, model provider or controller replica MUST NOT stop the domain silently: work MUST either continue (failover) or enter a recorded degraded state that pauses dispatch, keeps merges and deploys frozen and opens an escalation within 5 minutes (proposal). A failover drill per round MUST be recorded. In View A this requirement is not met and L4 MUST NOT be claimed.

#### SF-ARC-009 Scheduling, queueing and capacity accounting

*Components:* C-BUILDNODE, C-ORCH, C-VMRUN · *Nature:* service · *Level:* L4 · *Phase:* P2 · *Verify:* test

Work sent to build nodes and runners MUST go through a queue with leases, heartbeats (interval ≤ 30 s, proposal), bounded retries with exponential backoff and jitter, and idempotent task identifiers, so that a lost node causes re-dispatch, not duplicate merges. Capacity (queued, running, failed, retried) MUST be recorded per round so that the planner can size rounds, and queue age MUST be an operational SPI with an alert threshold.

#### SF-ARC-010 Ephemeral, hermetic execution substrate

*Components:* C-BUILDNODE, C-CI, C-VMRUN · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Runners that execute untrusted code or gates MUST start from a pinned image identified by digest, retain nothing between jobs, and pin toolchains by version and digest. A gate whose outcome depends on which host ran it is not an oracle: the factory MUST re-run a sample of gate executions (≥ 2% of runs per round, proposal) on a different runner and record disagreements as flakiness evidence; a gate with disagreement above 1% (proposal) MUST be quarantined from merge authority until fixed.

#### SF-ARC-011 Model hosts are pinned and recorded

*Components:* C-LLM, C-MODELHOST · *Nature:* module, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every model call MUST be made through the provider adapter with an explicit, pinned model identifier (including snapshot or date where the provider offers one); unpinned aliases MUST be rejected at configuration load. The identifiers in use MUST appear in the configuration tuple of every ledger event that depends on them. A change of model identity is a configuration change that re-opens level claims (SF-ASR-006).

## 5. Technical versus organizational governance

The paper's first version folded two kinds of governance into one group. This specification keeps them apart, because they fail differently and are owned by different people.

| | Technical governance | Organizational governance |
|---|---|---|
| What | Gates, merge policy, prohibitions, permissions, the sealed constitution, self-modification guard, thresholds | Service ownership, architectural authority, data governance, regulatory accountability, separation of duties, change management, charter, objective validation |
| Enforced by | Machines: policy engine, gates, control plane | People and organizational process, recorded in the ledger |
| Components | C-POLICY, C-STANDARDS, C-SELFGUARD, C-KILL, C-GATES | No component in the model (model gap); records tagged C-STANDARDS / C-POLICY |
| Fails by | Bypass, gaming, mis-calibration | Drift of intent, absent owner, rubber-stamping, out-of-practice humans [R101] |
| Chapter | 08 §2–§4, §6 | 08 §5 |

#### SF-ARC-012 Two governance registers

*Components:* C-POLICY, C-STANDARDS, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The factory MUST maintain two separate, versioned registers: a *technical governance register* listing every machine-enforced policy, gate, threshold and sealed item with its enforcement point and version; and an *organizational governance register* listing, per domain, the service owner, architectural authority, data steward, regulatory accountability, accountable owner, approvers and on-call escalation owners, with dates of appointment. Each entry in either register MUST name a responsible person or role. A domain whose organizational register is incomplete MUST NOT be promoted (chapter 10).

## 6. Trust boundaries

Nine trust boundaries cross the architecture. Chapter 05 gives a STRIDE analysis for each, with the controlling requirements.

| ID | Boundary | What crosses it | Default trust of incoming data |
|---|---|---|---|
| B1 | Intake: outside world → factory | Issues, briefs, prompts, documents, signals | Untrusted |
| B2 | Agent sandbox ↔ host and tools | Tool calls, file writes, process execution, network | Agent output untrusted |
| B3 | Factory ↔ model providers | Prompts out, completions in | Completions untrusted |
| B4 | Factory ↔ source repository and merge | Repository content in, changes out | Repository content untrusted |
| B5 | Build and CI → artifact registry | Built artifacts, provenance | Trusted only with verified provenance |
| B6 | Release → production | Deployments, migrations, traffic shifts | Deploy controller verifies independently |
| B7 | Control plane and identity provider ↔ factory | Credentials out; halt, revoke, freeze in | Control plane authoritative |
| B8 | Governance zone ↔ self-evolution | Proposals in; sealed digests, held-out results out | Proposals untrusted |
| B9 | Supply chain → factory | Model adapters, skills, tools, dependencies, images | Untrusted until admitted |

```mermaid
flowchart TB
  EXT[Outside world: issues, docs, web]:::untrusted
  REPO[Source repository content]:::untrusted
  SUP[Dependencies, skills, tools, images]:::untrusted
  MP[Model providers]:::untrusted
  subgraph F[Factory]
    IN[Intake + quarantine parser]
    ORCH[Controller]
    subgraph S[Sandbox]
      AG[Agent]
    end
    GATES[Gates in CI]
    LED[Ledger]
    EVO[Self-evolution]
  end
  GOV[Governance zone: charter, constitution, held-out]:::gov
  REG[Artifact registry]
  PROD[Production via deploy controller]
  CP[Control plane + identity provider]:::gov
  EXT -- B1 --> IN
  AG <-- B2 --> ORCH
  AG <-- B3 --> MP
  REPO -- B4 --> AG
  GATES -- B4 merge --> REPO
  GATES -- B5 --> REG
  REG -- B6 --> PROD
  CP -- B7 --> F
  EVO <-- B8 --> GOV
  SUP -- B9 --> F
  classDef untrusted fill:#fde2e2,stroke:#b33
  classDef gov fill:#e2ecfd,stroke:#336
```

*Figure 01-2. Trust boundaries B1–B9.*

#### SF-ARC-013 Every flow across a boundary is declared

*Components:* C-KG, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Every data or control flow that crosses B1–B9 MUST be declared in the deployment manifest with its boundary, direction, data contract (chapter 09 schema where one exists), authenticating identity and the policy that mediates it. An undeclared flow found by inspection or by egress monitoring is a defect that blocks promotion. The threat model (SF-SEC-001) MUST be re-reviewed whenever a declared flow is added or changed.

#### SF-ARC-014 Fail closed on loss of a trust anchor

*Components:* C-CI, C-KILL, C-MERGER, C-TELEMETRY · *Nature:* artifact, module, policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

If the ledger endpoint, the identity provider, the policy engine or the constitution digest check is unavailable or returns an error, the factory MUST fail closed: no merge, no release, no deploy and no verdict MAY be produced until the anchor is restored, and the condition MUST be recorded (in the ledger when it returns, and in an out-of-band alert immediately). Dispatch of generation MAY continue only into a quarantine branch that cannot merge.

## 7. Versions and identities of components

#### SF-ARC-015 Every component reports its version and digest

*Components:* C-CAPREG, C-GATES, C-ORCH, C-POLICY · *Nature:* artifact, module, policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every deployed component MUST expose its version and the digest of its code or content, and the factory MUST assemble from them the configuration tuple (chapter 07) recorded on every ledger event. The capability registry MUST list each component's claimed capabilities with a proof command, and the gate set digest MUST change when any gate, gate configuration or threshold changes.

#### SF-ARC-016 Architecture model drift check

*Components:* C-KG, C-ONTO · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

The knowledge graph MUST hold both the canonical component model and the deployed configuration, typed by the ontology, and a check MUST report every difference between them (a component deployed but not modelled, a relationship used but not declared, a modelled control not deployed). Differences MUST be resolved or recorded as accepted deviations before a promotion record is signed.

## 8. Failure modes and handling

| Failure | Detection | Handling | Requirement |
|---|---|---|---|
| A path to merge bypasses gates after a configuration change | Graph query on deployed configuration | Block configuration change; escalate | SF-ARC-002 |
| Generator zone gains a merge or deploy credential | Identity inspection; probe in drill | Revoke; treat as security incident | SF-ARC-006, SF-CTL-001 |
| Build node or model provider lost | Heartbeat expiry; adapter errors | Failover or recorded degraded state with merges frozen | SF-ARC-008 |
| Gate result varies by host | Re-run sampling | Quarantine gate from merge authority | SF-ARC-010 |
| Ledger or identity provider unavailable | Health check | Fail closed; out-of-band alert | SF-ARC-014 |
| Model identity changes under a stable alias | Configuration load rejects alias | Pin; re-open level claims | SF-ARC-011 |
| Deployed system drifts from the model | Drift check | Resolve or accept before promotion | SF-ARC-016 |

## 9. Open issues

1. The ledger append endpoint and the organizational governance roles are not components in the canonical model. Adding them (for example as a service and a role) would let the graph check their placement; this specification tags them against existing components until the model changes.
2. View C assumes one control plane for several factories. Whether interacting factories need a shared ledger or federated ledgers with cross-anchoring is open.
3. Zone separation is specified by identity and permission; physical or account separation is stronger but not required at L3.
