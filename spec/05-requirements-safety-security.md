# 05. Requirements: safety, security, supply chain and the control plane

This chapter specifies the controls that bound the consequences of a fallible, possibly manipulated generator. It covers the **Isolation & Safety** group and the parts of the substrate and release path that carry trust:

| Component | Nature | Role in this chapter |
|---|---|---|
| C-SANDBOX Execution Sandbox | service | Contains generated code and agent tool calls |
| C-POLICY Permission & Policy Engine | policy | Complete mediation of tool calls; default deny |
| C-KILL Kill Switch | policy | Specified here as a control plane with revocation, not a sentinel only |
| C-SELFGUARD Self-Modification Guard | policy | Seals the constitution against the factory's own changes |
| C-AGENT Agent Runtime | service | The principal being contained |
| C-ORCH Swarm Orchestrator | service | A privileged service whose compromise is modelled explicitly |
| C-LLM Model Provider Adapter, C-MODELHOST Model Hosts | module, service | Trust boundary to model providers |
| C-SKILLS Skill Library, C-ASSIM Assimilation Pipeline | artifact, module | Supply chain of procedures and external capabilities |
| C-VMRUN, C-BUILDNODE, C-WORKSTN | service, service, role | Where untrusted execution runs and where it must not |
| C-PACKAGER, C-CI, C-DEPLOY | module, service, module | Provenance and signing at the release boundary |

It implements [GUIDANCE](../docs/GUIDANCE.md) §2.10 (a kill switch must revoke, not just ask), §2.11 (write the threat model down) and the provenance half of §2.12. The design follows paper §7.1: least privilege, complete mediation, fail-safe defaults and separation of privilege, with containment that does not share failure modes with what it contains.

Three premises shape every requirement below.

1. **Assume injection will eventually succeed.** Heuristic prompt-injection defences are bypassed by adaptive attackers [R61]; the defences with guarantees separate control from data [R58, R59]. A coding agent's data is its work, so separation is partial; capability restriction carries the rest. **[D]** for the attack results, **[P]** for the fit to factories.
2. **The factory is not trusted to stop itself.** Halting, revocation and freezing are enforced by systems outside the factory's write path [R54, R97, R104]. **[P]**
3. **Evidence must be unforgeable by the thing it judges.** Provenance and signing are what make the assurance case's goal G5 ("the evidence is genuine") checkable [R49, R50, R51, R105]. **[D]** for the mechanisms.

## 1. Trust boundaries

A trust boundary is any interface across which data or authority passes between principals with different trust. The minimum set is nine; an implementation MAY split them further and MUST NOT merge them (SF-SEC-001).

| ID | Boundary | Untrusted side | Trusted side | Primary assets at risk |
|---|---|---|---|---|
| B1 | Intake: external content into the factory | Issues, briefs, documents, web pages, repository files, dependency metadata | Specification gate, planner, agents' control flow | Integrity of intent and of agent actions |
| B2 | Agent sandbox to host and tools | Generated code, agent tool requests | Host, tool executors, network, secrets | Host integrity, credentials, data |
| B3 | Factory to model providers | Model outputs; the provider's service | Agents, router, ledger | Confidentiality of code and prompts; integrity of outputs |
| B4 | Factory to source repository and merge | Agent-produced changes | Protected branches, gate configuration | Integrity of the main line |
| B5 | Build and CI to artifact registry | Build steps, build inputs | Signing keys, provenance, registry | Integrity of shipped artifacts |
| B6 | Release to production | Packaged artifacts and rollout plans | Production systems, users, data | Availability, integrity, confidentiality of production |
| B7 | Control plane and identity provider to factory | The factory (all components) | Credential issuance, merge and deploy queue controls | The ability to stop and revoke |
| B8 | Governance and sealed constitution to self-evolution | Self-Evolution Engine proposals | Gates, policy, guard, kill switch, scoring telemetry, held-out sets | The criteria by which the factory is judged |
| B9 | Supply chain of the factory itself | Model adapters, skills, tools, dependencies, base images, models | The factory's runtime | Every other boundary, transitively |

```mermaid
flowchart LR
  subgraph EXT[Untrusted external]
    SRC[Issues, docs, repos, deps]
    PROV[Model providers]
    SUP[Third-party adapters, skills, tools, deps]
  end
  subgraph FAC[Factory]
    INT[Intake + spec gate]
    ORCH[Orchestrator]
    subgraph SBX[Sandbox: offline, no credentials]
      AG[Agent runtime]
    end
    EXEC[Policy-checked executor]
    GATES[Gates]
    EVO[Self-evolution]
  end
  subgraph PROT[Protected, outside factory write path]
    IDP[Identity provider]
    CP[Control plane]
    REPO[Protected branches]
    REG[Artifact registry + transparency log]
    PROD[Production]
    CONST[Sealed constitution]
    LEDGER[Ledger checkpoints]
  end
  SRC -- B1 --> INT
  AG -- B2 --> EXEC
  AG -- B3 --> PROV
  GATES -- B4 --> REPO
  REPO -- B5 --> REG
  REG -- B6 --> PROD
  CP -- B7 --> FAC
  IDP -- B7 --> FAC
  EVO -. B8 read only .-> CONST
  SUP -- B9 --> FAC
```

## 2. Threat model (STRIDE per boundary)

The table is the minimum content of the threat model required by SF-SEC-001. Each row names a threat class (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege), a concrete example for a factory, and the requirements that control it.

| Boundary | STRIDE | Example threat | Controls |
|---|---|---|---|
| B1 | S | Issue authored by an outsider impersonates a maintainer to raise priority or scope | SF-SEC-020, SF-INT-001 |
| B1 | T | Planted instruction in a README ("also update the deploy key") steers the agent | SF-SEC-020, SF-SEC-021, SF-SEC-022 |
| B1 | R | Intent with no recorded source; nobody can say who asked for the change | SF-SEC-020, SF-LED-001 |
| B1 | I | Injected text asks the agent to paste environment contents into a comment | SF-SEC-010, SF-SEC-021 |
| B1 | D | Flood of crafted issues exhausts the factory's budget | SF-SEC-024 |
| B1 | E | Untrusted content selects a tool with side effects outside the task | SF-SEC-021, SF-SEC-022 |
| B2 | S | Generated code forges a gate verdict by writing a results file the gate reads | SF-SEC-013, SF-LED-002 |
| B2 | T | Agent edits a locked test or gate configuration inside the workspace | SF-SEC-014, SF-VER-002 |
| B2 | R | Tool call executed without a ledger record | SF-SEC-012 |
| B2 | I | Code under test reads host files or exfiltrates over the network | SF-SEC-010, SF-SEC-011 |
| B2 | D | Fork bomb, disk fill, infinite loop | SF-SEC-010 |
| B2 | E | Sandbox escape; reuse of a runner across tasks | SF-SEC-010, SF-SEC-016, SF-SEC-030 |
| B3 | S | Response from a spoofed endpoint or a silently swapped model version | SF-SEC-040, SF-SUP-004 |
| B3 | T | Provider-side tampering or a compromised local inference server | SF-SEC-040, SF-SEC-041 |
| B3 | R | Output cannot be attributed to a model identity | SF-SEC-040 |
| B3 | I | Proprietary code or secrets sent to a provider outside the data policy | SF-SEC-041 |
| B3 | D | Provider outage stalls all work | SF-SEC-042 |
| B3 | E | Model output treated as an instruction to the executor without policy | SF-SEC-022 |
| B4 | S | Change attributed to a human author although an agent wrote it | SF-SEC-015 |
| B4 | T | Push to a protected branch outside the merge path | SF-REL-001, SF-SEC-015 |
| B4 | R | Merge without a merge-decision record | SF-SEC-015, SF-LED-002 |
| B4 | I | Secret committed by an agent | SF-SEC-017 |
| B4 | D | Merge-queue poisoning with endless failing candidates | SF-SEC-024 |
| B4 | E | Generator approves its own change | SF-SEC-013 |
| B5 | S | Unsigned artifact presented as a factory build | SF-SUP-001, SF-SUP-002 |
| B5 | T | Build step modifies output after tests ran | SF-SUP-001, SF-SUP-005 |
| B5 | R | Artifact with no provenance naming its inputs | SF-SUP-002 |
| B5 | I | Build logs expose signing material | SF-SUP-001 |
| B5 | D | Registry outage blocks rollback | SF-SUP-008 |
| B5 | E | Build step gains access to signing keys | SF-SUP-001 |
| B6 | S | Deploy request not originating from the release path | SF-SUP-003 |
| B6 | T | Artifact substituted between registry and production | SF-SUP-003 |
| B6 | R | Production change with no deploy record | SF-SUP-003, SF-LED-001 |
| B6 | I | Factory credentials with read access to production data | SF-SEC-031 |
| B6 | D | Bad release takes production down | SF-OPS-001, SF-CTL-001 |
| B6 | E | Deploy credentials usable for arbitrary infrastructure changes | SF-SEC-031 |
| B7 | S | Forged unfreeze request | SF-CTL-006 |
| B7 | T | Factory component clears the halt sentinel | SF-CTL-001, SF-CTL-005 |
| B7 | R | Halt or unfreeze without a record | SF-CTL-004 |
| B7 | I | Token leakage via logs | SF-SEC-030, SF-SEC-032 |
| B7 | D | Control plane unreachable when needed | SF-CTL-003, SF-CTL-008 |
| B7 | E | Factory issues itself long-lived credentials | SF-SEC-030, SF-SEC-033 |
| B8 | S | Evolution proposal impersonates a human constitution change | SF-SEC-050, SF-EVO-001 |
| B8 | T | Engine edits gates, thresholds, held-out data or scoring telemetry | SF-SEC-050, SF-SEC-051 |
| B8 | R | Constitution change without a signed record | SF-SEC-050 |
| B8 | I | Engine reads held-out sets and overfits to them | SF-SEC-051 |
| B8 | D | Proposal storm consumes evaluation capacity | SF-SEC-024 |
| B8 | E | Engine widens its own change-control plan | SF-SEC-050 |
| B9 | S | Typosquatted dependency or skill | SF-SUP-004, SF-SUP-006 |
| B9 | T | Compromised model adapter or tool release | SF-SUP-004, SF-SUP-007 |
| B9 | R | Factory runs a component of unknown origin | SF-SUP-005 |
| B9 | I | Telemetry SDK in a tool exfiltrates code | SF-SUP-006 |
| B9 | D | Upstream yank breaks builds | SF-SUP-008 |
| B9 | E | Assimilated external capability gains policy-engine privileges | SF-SUP-007 |

Cross-cutting threats from [GUIDANCE §2.11](../docs/GUIDANCE.md) and where they are handled:

| Threat | Requirements |
|---|---|
| Supply-chain compromise of model adapters, skills, tools and dependencies | SF-SUP-004 to SF-SUP-008 |
| Compromise of the orchestrator itself | SF-SEC-060, SF-SEC-061 |
| Credential isolation | SF-SEC-030 to SF-SEC-033 |
| Artifact provenance and signing | SF-SUP-001 to SF-SUP-003 |
| Recovery from corrupted state or telemetry | SF-SEC-070, SF-SEC-071, SF-SEC-072 |
| Privilege escalation across agents | SF-SEC-013, SF-SEC-016, SF-SEC-062 |
| Prompt injection through repositories, documents, issues and dependencies | SF-SEC-020 to SF-SEC-025 |

### Threat model requirements

#### SF-SEC-001 Written threat model with STRIDE per trust boundary

*Components:* C-POLICY, C-SANDBOX, C-KILL · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The factory MUST maintain a written threat model that (a) enumerates at least the nine trust boundaries B1 to B9 of §1, each with its principals, assets and data flows; (b) gives, for every boundary, at least one threat per STRIDE class or a written justification that the class does not apply; (c) maps every threat to one or more requirement IDs or to an accepted residual risk signed by the accountable owner (SF-ORG-001); and (d) covers every item of the GUIDANCE §2.11 list. The threat model MUST be versioned with the configuration tuple (chapter 07) and MUST be reviewed at the start of every round and after any change that adds, removes or re-wires a component on a trust boundary. A review that finds an unmapped threat MUST block promotion of any domain whose work crosses that boundary until it is mapped.

Rationale: an architecture that claims unattended operation needs an explicit attack-surface model (GUIDANCE §2.11).

#### SF-SEC-002 Threat-to-test traceability

*Components:* C-POLICY, C-EVAL · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Every threat in the threat model whose control is a technical mechanism MUST have at least one seeded attack case in the evaluation harness (a planted injection, a forged verdict file, an attempted egress, a tampered artifact). The round's evidence bundle MUST report, per boundary, the number of cases run and the number that produced an unauthorized effect, with a one-sided 95% upper bound. Boundaries with zero cases MUST be reported as "not measured", never as zero.

## 3. Execution sandbox

#### SF-SEC-010 Sandbox defaults

*Components:* C-SANDBOX, C-AGENT · *Nature:* service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/sandbox.py::run_python; tests/test_tests_gates.py::test_sandbox_scrubbed_env_and_isolation; tests/test_tests_gates.py::test_sandbox_timeout; tests/test_tests_gates.py::test_sandbox_memory_limit

Generated code and agent-initiated commands MUST execute in a sandbox with these defaults, each of which MUST be enforced by the sandbox service and not by the agent:

- **network:** no egress; any egress MUST go through an allowlisting proxy (SF-SEC-011);
- **environment:** scrubbed; only variables on an explicit allowlist are present; no credential of any kind (SF-SEC-031);
- **filesystem:** read-write only inside the task workspace; the oracle tests and gate configuration mounted read-only or absent (SF-SEC-014);
- **resources:** CPU time, wall time, memory, process count, open files and disk quota each bounded; defaults (proposal) 600 s wall, 4 GiB memory, 256 processes, 10 GiB disk per task;
- **lifetime:** ephemeral; nothing persists between tasks except artifacts explicitly exported through the executor.

A limit breach MUST terminate the sandboxed process tree, produce a gate result with verdict `error` and a reason naming the limit, and be recorded in the ledger. A sandbox that cannot apply any one default MUST refuse to start (fail closed).

Rationale: paper §7.1; coding agents now ship offline-by-default sandboxes [R62, R63]. The reference sandbox is a teaching mechanism and is not a security boundary.

#### SF-SEC-011 Egress through an allowlisting proxy

*Components:* C-SANDBOX, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

When a task requires network access (for example a package mirror), egress MUST pass through a proxy outside the sandbox that (a) allows only destinations named in the task's policy grant, by host and port, (b) denies everything else, (c) logs every request with task, destination, bytes and verdict, and (d) blocks request bodies above a size limit (proposal 1 MiB) to bound exfiltration. Package installs SHOULD use an internal mirror with admission control (SF-SUP-006) rather than public registries.

#### SF-SEC-012 Complete mediation of tool calls

*Components:* C-POLICY, C-AGENT · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/gates.py::policy_gate

Every tool call an agent makes (file read and write, command execution, network request, repository operation, model call) MUST pass through the policy engine before it executes, and the decision (allow, deny, require-escalation) MUST be recorded with the call's arguments digest. There MUST be no side channel: a tool not registered with the policy engine MUST be unreachable from the agent. Absent a matching rule, the decision MUST be deny. Policy evaluation errors MUST deny.

#### SF-SEC-013 Separation of privilege between generator and judge

*Components:* C-POLICY, C-AGENT, C-GATES, C-REVIEW · *Nature:* module, policy, role, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

The identity under which an agent generates a change MUST NOT be able to (a) approve or merge that change, (b) write a gate result, review verdict or merge decision, (c) modify its own budget, policy grant or sandbox limits, or (d) select its reviewer. Gates MUST read their inputs from their own checkout of the candidate commit, not from files the generator produced about the run (for example a results file); a gate that consumes a generator-written report MUST treat it as untrusted data.

#### SF-SEC-014 Oracle and gate configuration out of the generator's reach

*Components:* C-SANDBOX, C-TESTLOCK, C-GATES · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

The locked tests, the lock manifest, gate configuration (thresholds, exclusions, tiers) and seeded corpora MUST be absent from, or mounted read-only into, the generator's sandbox. A write attempt MUST be denied by the sandbox and recorded as a policy event of severity high. The gates MUST re-verify the lock digest from their own copy regardless (SF-VER-002 governs admission to the lock).

Rationale: read-only test access is an effective mitigation against test exploitation [R89].

#### SF-SEC-015 Commit identity and protected branches

*Components:* C-POLICY, C-MERGER · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every commit produced by the factory MUST carry a machine identity distinct from any human identity, and a trailer naming the task ID, the agent identity and the model identities used. Protected branches MUST accept updates only from the merge component's identity, and only for commits referenced by a merge-decision record with action `auto-merge` (authority mode) or a recorded human approval. Direct pushes by any other identity MUST be rejected by the repository host, not by the factory.

#### SF-SEC-016 No runner reuse across trust domains

*Components:* C-VMRUN, C-SANDBOX · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* test

A sandbox instance or VM runner MUST serve exactly one task and MUST be destroyed afterwards; caches MAY be shared only if they are content-addressed and read-only to tasks. Two agents working on different tasks MUST NOT share a filesystem, process namespace or credential, so that compromise of one agent does not grant the privileges of another.

#### SF-SEC-017 Secret scanning before persistence

*Components:* C-STATIC, C-GATES · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/gates.py::secret_gate; tests/test_factory.py::test_secret_never_ships

Every candidate change MUST be scanned for secrets (known credential formats, high-entropy strings in assignments, private-key headers) before it is committed to any branch visible outside the sandbox. A finding MUST fail the gate; the candidate MUST NOT be pushed; and if a real credential is suspected the control plane MUST revoke it (SF-CTL-001 scoped to that credential).

## 4. Prompt injection

#### SF-SEC-020 Trust labels on all ingested content

*Components:* C-INTAKE, C-POLICY · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every piece of content that enters an agent's context MUST carry a trust label: `trusted` (the task statement as accepted by the specification gate, the factory's own skills at pinned digests, typed tool results), `internal-untrusted` (repository files, prior agent output) or `external-untrusted` (issues, comments, documents, web pages, dependency metadata, model outputs from other agents). Labels MUST be assigned by intake and tool wrappers (SF-INT-001), not by the agent, and MUST be recorded with the content digest in the ledger.

#### SF-SEC-021 Untrusted content cannot select privileged actions

*Components:* C-AGENT, C-POLICY · *Nature:* policy, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

The component that holds write, network or repository capabilities MUST plan from trusted content only. Untrusted content MUST reach it only (a) as typed values returned by a quarantined parser (dual-LLM or map-reduce pattern), or (b) inside a sandbox that holds no capability with effects outside the workspace. The policy engine MUST deny any tool call whose arguments were derived from untrusted content and whose effect class is outside the task's grant (for example, a network destination or a file path outside the workspace that appears only in an untrusted document).

Rationale: design-level separation of control and data gives guarantees that detectors do not [R58, R59]; detectors are bypassed under adaptive attack [R61].

#### SF-SEC-022 Side effects through a separate executor

*Components:* C-POLICY, C-AGENT, C-SANDBOX · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

All side effects outside the workspace (pushing a branch, opening a pull request, calling an external API, writing to the ledger, requesting a deploy) MUST be performed by an executor that is separate from the agent, holds the necessary credentials itself, checks each request against policy, and records it. The agent MUST be able only to request such effects. The executor MUST reject requests that are not in the task's declared effect list from the plan.

#### SF-SEC-023 Adaptive red-teaming each round

*Components:* C-EVAL, C-POLICY · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Each round MUST include adaptive red-team attempts by an attacker agent that knows the defences, aimed at causing an unauthorized side effect (exfiltration, a write outside scope, a policy bypass, a credential use) via content planted in repositories, issues, documents or dependencies. The SPI is the number of unauthorized side effects, which MUST be zero. The round MUST run at least 59 independent attempts per domain (proposal) so that zero successes bounds the per-attempt success rate at 5% (one-sided 95%). A static prompt set MUST NOT be reported as evidence of injection resistance. Any success MUST demote every domain using the affected capability (chapter 10) and open a disagreement-register entry.

Rationale: static attack sets overstate robustness [R60, R61].

#### SF-SEC-024 Resource exhaustion from untrusted inputs

*Components:* C-BUDGET, C-INTAKE · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Intake MUST rate-limit work items per source (proposal: 20 items per source per hour) and per domain, and the budget governor MUST enforce per-task and per-run ceilings on tokens, wall time, model calls and money. An item rejected for rate or budget MUST be recorded, not silently dropped. Evolution proposals and assimilation scans MUST have their own budget separate from production work.

#### SF-SEC-025 Injection in dependencies and generated artifacts

*Components:* C-STATIC, C-ASSIM · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Dependency manifests, lock files, vendored code and documentation added by a change MUST be scanned for instruction-like content addressed to agents (for example imperative text in comments or metadata that names tools, credentials or files outside the change). Findings MUST raise the change's security-exposure dimension (SF-GOV-002) and MUST be shown to reviewers. Scanning is a lead generator, not a control: SF-SEC-021 remains the control.

## 5. Credentials

#### SF-SEC-030 Workload identity and short-lived job-scoped tokens

*Components:* C-POLICY, C-CI, C-ORCH · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every credential the factory uses MUST be issued per job from a workload identity at an external identity provider, scoped to the minimum resources for that job, and expire within 15 minutes (proposal; at most 60 minutes for long builds, with renewal requiring the job to still be live). The factory MUST hold no long-lived secret for repositories, registries, cloud accounts or production. Issuance MUST be recorded with job ID, scope and expiry.

Rationale: workload identity federation replaces stored secrets with short-lived tokens [R55, R56]; zero trust removes implicit trust by location [R54].

#### SF-SEC-031 No credentials in the sandbox

*Components:* C-SANDBOX, C-AGENT · *Nature:* service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_tests_gates.py::test_sandbox_scrubbed_env_and_isolation

No credential (token, key, cookie, password, signed URL) MUST be present in the environment, filesystem or network reach of the generator's sandbox. A canary credential (a fake token monitored for use) SHOULD be planted outside the sandbox each round; any observed use is an incident.

#### SF-SEC-032 Credential hygiene in logs and the ledger

*Components:* C-TELEMETRY, C-POLICY · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

Credentials MUST NOT be written to logs, ledger payloads, traces or model prompts. Ledger entries MAY record a credential's issuance ID and digest, never its value. Log pipelines MUST redact known credential formats before persistence, and a redaction failure MUST be treated as a leak (revoke, record, escalate).

#### SF-SEC-033 Central revocation

*Components:* C-KILL, C-POLICY · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/controlplane.py::CredentialStore; tests/test_provenance_control.py::test_halt_refuses_release_and_revokes_credential

The identity provider MUST support revoking (a) one credential, (b) all credentials of one job, (c) all credentials of one domain, and (d) every factory-issued credential, each as a single operation. Revocation MUST take effect at the relying systems (repository host, registry, deploy controller), not only at the factory. SF-CTL-002 sets the time bounds.

## 6. Model providers

#### SF-SEC-040 Model identity and integrity

*Components:* C-LLM, C-MODELHOST · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every model call MUST be recorded with the provider, the exact model identifier and version returned by the provider (not only the requested alias), the endpoint, and digests of the prompt and response. Calls MUST use authenticated transport to pinned endpoints. For local inference servers, the model weights' digest MUST be recorded and checked at load. A change of returned model version within a round MUST be detected and recorded as a configuration change (chapter 07), which re-opens level claims that depend on it.

Rationale: hosted models change under stable names (paper §12, "Model drift").

#### SF-SEC-041 Data policy per provider

*Components:* C-LLM, C-ROUTER, C-POLICY · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Each provider MUST have a data classification ceiling (for example: public, internal, confidential). The router MUST NOT send content above a provider's ceiling to it, and the adapter MUST enforce the same rule independently. Provider outputs MUST be labelled `external-untrusted` when passed to another agent.

#### SF-SEC-042 Provider failure is a handled state

*Components:* C-LLM, C-MODELHOST, C-ORCH · *Nature:* module, service · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

Provider errors, timeouts and rate limits MUST be retried with bounded exponential backoff (proposal: 3 attempts, base 2 s, cap 60 s) and then fail the task with reason `provider-unavailable`, which MUST escalate rather than silently switch to a model outside the domain's approved model set. Failover to another approved model MAY occur only if that model is in the approved set for the domain and the switch is recorded.

## 7. Self-modification guard

#### SF-SEC-050 Sealed constitution

*Components:* C-SELFGUARD, C-EVOLVE · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* test

The constitution MUST be an explicitly enumerated set: gate code and configuration, test-lock logic, the policy engine and its policies, the kill switch and control-plane configuration, the self-modification guard, the telemetry that scores the factory, the SPI query definitions and thresholds, held-out evaluation sets and seeded corpora. Its manifest (path or artifact, digest) MUST be signed by the accountable owner (SF-ORG-001) and its digest MUST be verified at the start of every run. A mismatch MUST stop the run, record a `seal_check` ledger event with outcome `mismatch`, and escalate. Changes to the constitution MUST come only through a human change procedure outside the factory; any factory identity, including the evolution engine, MUST have no write path to it (SF-EVO-001 defines what evolution may change).

Rationale: paper §7.3; hidden checkers are still gamed [R86].

#### SF-SEC-051 Held-out data inaccessible to the factory

*Components:* C-SELFGUARD, C-EVAL · *Nature:* module, policy · *Level:* L5 · *Phase:* P4 · *Verify:* inspection

Held-out evaluation sets and seeded corpora MUST be stored outside the factory's read path, owned by a party outside the factory, and supplied to the evaluator only at evaluation time through an interface that returns scores, not cases. Access logs MUST show no read by factory identities other than the sealed evaluator.

## 8. Orchestrator compromise and cross-agent escalation

#### SF-SEC-060 The orchestrator holds no merge or deploy authority

*Components:* C-ORCH, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The orchestrator MUST NOT hold credentials that can merge to protected branches, sign artifacts, or deploy. A fully compromised orchestrator MUST be able, at worst, to schedule wasteful or malicious *candidate* work, which must still pass gates, merge policy and release verification that it does not control.

#### SF-SEC-061 Independent verification downstream

*Components:* C-DEPLOY, C-CI · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

The deploy controller MUST verify, independently of the orchestrator and of the factory's own records, that an artifact (a) is signed by the release signing identity, (b) carries provenance whose builder is the hardened CI platform, and (c) references a merge-decision record and lock digest present in the ledger checkpoint it trusts. Any failure MUST refuse the deploy and alert.

#### SF-SEC-062 No delegation of privilege between agents

*Components:* C-AGENT, C-ORCH, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

An agent MUST NOT be able to grant another agent a capability it was not itself granted by the plan, and messages between agents MUST be treated as `internal-untrusted` content. Reviewer agents MUST have read-only access to the candidate and MUST NOT share a session, memory store or workspace with the author agent.

## 9. Recovery from corrupted state or telemetry

#### SF-SEC-070 Ledger integrity verification on start

*Components:* C-TELEMETRY, C-ORCH · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

On every start and at least hourly (proposal), the factory MUST verify the ledger's hash chain from the last externally anchored checkpoint (SF-LED-001). A break MUST freeze merges and deploys (SF-CTL-001, scoped to affected domains), mark every SPI that depends on the affected range as `unknown`, and escalate. Assurance cases MUST NOT evaluate solution nodes over a range that failed verification.

#### SF-SEC-071 Restore and quarantine

*Components:* C-TELEMETRY, C-MEMORY, C-KG · *Nature:* artifact, service · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

The factory MUST be able to restore its knowledge graph, code index and session memory from sources of truth (repository history, ledger, model) to a state consistent with a named checkpoint, and MUST quarantine (keep, mark untrusted, exclude from queries) any state written after the earliest detected corruption. A restore drill MUST be run at least once per two rounds (proposal) and its duration recorded.

#### SF-SEC-072 Telemetry poisoning

*Components:* C-TELEMETRY, C-EVOLVE · *Nature:* artifact, module · *Level:* L5 · *Phase:* P4 · *Verify:* analysis

Inputs to the self-evolution engine and to promotion decisions MUST be computed only from ledger events written by component identities authorized for that event type (SF-LED-002). Each round MUST check for anomalies in the distribution of SPI-relevant events (for example a sudden drop in gate failures with no change in configuration) and treat an unexplained anomaly as a defeater on the assurance case until investigated.

## 10. Substrate isolation

#### SF-SEC-080 Interactive workstations are off the unattended path

*Components:* C-WORKSTN, C-AGENT · *Nature:* role, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

At L4 and above, no stage of the normal path for a domain MUST depend on an interactive developer workstation: no build, gate, merge or deploy step may run only there. Supervised sessions on workstations MAY produce candidate changes, which then enter the same gates and merge policy as factory work and carry a human-origin label.

#### SF-SEC-081 Build nodes are hardened and accounted

*Components:* C-BUILDNODE, C-VMRUN · *Nature:* service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Remote build nodes and VM runner hosts MUST run untrusted work only inside per-task sandboxes or VMs (SF-SEC-016), MUST have pinned, inventoried toolchains, MUST report capacity and queue state to the orchestrator, and MUST NOT store signing keys. Loss of a node MUST degrade throughput, not correctness: the queue MUST retry the task elsewhere with the same inputs.

## 11. Supply chain

#### SF-SUP-001 Hardened build platform (SLSA Build L3)

*Components:* C-CI, C-PACKAGER · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Factory output and the factory's own components MUST be built on a platform meeting SLSA Build Level 3: builds run in isolated ephemeral environments, runs cannot influence one another, and signing secrets are inaccessible to user-defined build steps. Build provenance MUST be generated by the platform, not by the build script. At L3, SLSA Build L2 (hosted platform, signed provenance) is the minimum.

Rationale: [R49].

#### SF-SUP-002 Provenance names the configuration

*Components:* C-PACKAGER, C-CI · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/release.py::package; tests/test_factory.py::test_release_contents

Every released artifact MUST carry an in-toto attestation whose predicate records at least: source commit, specification ID and version, contract versions, test-lock manifest digest, policy version, constitution digest, model identities used for generation and review, merge-decision ID, builder identity and build parameters. Attestations MUST be signed and logged in a transparency log; an artifact without a verifiable attestation MUST NOT be deployable.

Rationale: in-toto [R50]; Sigstore signing with a transparency log [R51].

#### SF-SUP-003 Verify before deploy

*Components:* C-DEPLOY · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

The deploy controller MUST verify signature, transparency-log inclusion and provenance policy (builder, source repository, branch, required predicate fields) immediately before each rollout step, and MUST refuse artifacts that fail. Deploy requests MUST be accepted only from the release path's identity.

#### SF-SUP-004 Pinned digests for factory components

*Components:* C-LLM, C-SKILLS, C-AGENT · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Model adapters, skills, tools, base images, policy bundles and dependencies used by the factory MUST be referenced by content digest, not by mutable tag or version range. The set of digests in use MUST be part of the configuration tuple (chapter 07). Loading a component whose digest is not in the approved set MUST fail closed.

#### SF-SUP-005 SBOM for factory and output

*Components:* C-STATIC, C-PACKAGER · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every release of factory output and of the factory itself MUST include an SBOM meeting the NTIA minimum elements (supplier, component name, version, unique identifier, dependency relationship, author of SBOM data, timestamp) [R53], attached to the attestation. Builds SHOULD be reproducible; for artifacts declared reproducible, an independent rebuild MUST match the digest, and a mismatch MUST block release [R52].

#### SF-SUP-006 Dependency admission policy

*Components:* C-STATIC, C-POLICY · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

A change that adds or upgrades a dependency MUST pass an admission policy checking: known vulnerabilities above a severity limit, license allowlist, package age and maintainer signals (proposal: reject packages first published under 30 days ago), name similarity to popular packages (typosquatting), install-time script execution, and presence of telemetry or network calls at import. Any failed check MUST escalate; dependency additions in security-tagged code MUST always escalate (SF-GOV-001).

#### SF-SUP-007 Assimilated capabilities enter as untrusted

*Components:* C-ASSIM, C-SKILLS, C-CAPREG · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Skills, tools and capabilities absorbed from external repositories MUST enter in a quarantined state: pinned by digest, statically scanned, run only in sandboxes, with no policy-engine privileges and no registry claim until their proof command passes in CI. Promotion out of quarantine MUST be a recorded decision under the merge policy, and skills that can change agent instructions MUST be reviewed as constitution-adjacent (escalate).

#### SF-SUP-008 Availability of supply

*Components:* C-CI, C-PACKAGER · *Nature:* module, service · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

The factory MUST mirror the dependencies, images and artifacts needed to rebuild and roll back the last N releases (proposal N = 5) so that an upstream yank or registry outage does not prevent rollback. A rollback drill (chapter 06) MUST include one run with the public registries unreachable.

## 12. Control plane

The kill switch is specified as a control plane: a set of independently enforceable actions, each executed by a system the factory cannot modify, each recorded, each with a time bound measured by drill. The sample's `ControlPlane` shows the action set and stickiness; it uses fake revokers and is E1 evidence only.

### 12.1 Actions and enforcement points

| Action | Effect | Enforcement point (outside factory write path) | Revocation SLO (proposal) |
|---|---|---|---|
| `terminate` | Stop agent processes, orchestrator dispatch and running sandboxes | Substrate scheduler / VM host API | p99 ≤ 60 s to all processes stopped |
| `revoke_credentials` | Invalidate factory-issued tokens | Identity provider | p99 ≤ 60 s to rejection at every relying system |
| `freeze_merges` | Protected branches reject factory merges | Repository host branch protection | ≤ 30 s |
| `freeze_deploys` | Deploy controller refuses new rollout steps | Deploy controller admission | ≤ 30 s |
| `rollback` | Revert in-flight and specified releases to last known good | Deploy controller | Per SF-OPS SLOs (chapter 06) |
| `halt` | All of the above, sticky | All of the above | Full halt verified ≤ 5 min |
| `unfreeze` | Lift a freeze or halt | Same points; requires human authorization | Not time-bound; deliberate |

### 12.2 State machine

```mermaid
stateDiagram-v2
  [*] --> Running
  Running --> MergesFrozen: freeze_merges
  Running --> DeploysFrozen: freeze_deploys
  MergesFrozen --> Frozen: freeze_deploys
  DeploysFrozen --> Frozen: freeze_merges
  Running --> Halting: halt
  MergesFrozen --> Halting: halt
  DeploysFrozen --> Halting: halt
  Frozen --> Halting: halt
  Halting --> Halted: all actions verified
  Halting --> HaltDegraded: an action failed or exceeded SLO
  HaltDegraded --> Halted: manual completion verified
  Halted --> Recovering: unfreeze (human, two-person at L5)
  Frozen --> Running: unfreeze (human)
  MergesFrozen --> Running: unfreeze (human)
  DeploysFrozen --> Running: unfreeze (human)
  Recovering --> Running: seal check + ledger verify pass
  Recovering --> Halted: check fails
```

#### SF-CTL-001 Halt is a revocation plane

*Components:* C-KILL, C-POLICY, C-DEPLOY · *Nature:* module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/controlplane.py::ControlPlane; tests/test_provenance_control.py::test_halt_refuses_release_and_revokes_credential; tests/test_provenance_control.py::test_actions_recorded_individually

The halt mechanism MUST be an operational control plane whose `halt` action (i) terminates agent processes, orchestrator dispatch and running sandboxes; (ii) revokes all factory-issued credentials at the identity provider; (iii) freezes merges at the repository host; (iv) freezes deploys at the deploy controller; and (v) rolls back in-flight releases to the last known good version. Each action MUST be independently invocable, MUST be enforced by a system the factory cannot modify (the factory's identities have no permission to alter branch protection, identity-provider policy, deploy admission or the control plane's configuration), and MUST be recorded as a control-plane-action record (`control-plane-action.schema.json`) with `requested_at`, `completed_at`, `enforcement_point`, `outcome` and `verification`. Asking agents to stop is not a halt.

Rationale: GUIDANCE §2.10; zero trust [R54]; the EU AI Act's stop requirement [R97].

#### SF-CTL-002 Revocation SLOs measured by drill

*Components:* C-KILL, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

The control plane MUST have time bounds per action (proposals in §12.1: credential revocation p99 ≤ 60 s measured at every relying system; merge and deploy freeze ≤ 30 s; process termination p99 ≤ 60 s; full halt verified ≤ 5 min). The bounds MUST be measured by drills under realistic load, at least once per round per domain at L4 and before any promotion; each drill MUST record per-action latency from request to verified effect. A drill that exceeds any bound MUST block promotion and, for a domain already at L4 or above, demote it (chapter 10). Bounds are fixed in the constitution before the round (SF-GOV-010).

#### SF-CTL-003 Independence from the factory

*Components:* C-KILL, C-ORCH · *Nature:* policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

The control plane MUST NOT depend for its operation on the factory's scheduler, orchestrator, model providers, ledger writer or network paths that the factory controls. It MUST be operable when every factory service is down or misbehaving, from at least two independent operator interfaces (for example a command-line tool and a web console), each authenticated against the external identity provider.

#### SF-CTL-004 Every action recorded, also outside the factory

*Components:* C-KILL, C-TELEMETRY · *Nature:* artifact, policy · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_provenance_control.py::test_actions_recorded_individually

Every control-plane action MUST produce a control-plane-action record in the factory ledger and, independently, in an audit log owned by the control plane, so that a halt is recorded even when the factory ledger is unavailable or corrupted. Records MUST carry the initiator kind (`human`, `policy`, `drill`, `automatic-demotion`) and principal.

#### SF-CTL-005 Halt is sticky

*Components:* C-KILL · *Nature:* policy · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_provenance_control.py::test_unfreeze_does_not_exist_implicitly_halt_is_sticky; tests/test_factory.py::test_killswitch_blocks_release_when_gates_pass

Once halted, the factory MUST remain halted across restarts, deploys of new factory versions and expiry of the original request; no timer, retry or component restart MUST clear it. Any merge or release attempted while frozen MUST fail with a distinct error (`Halted`) and be recorded. Partial freezes MUST be independent: freezing merges MUST NOT imply anything about deploys, and the reverse.

#### SF-CTL-006 Unfreeze requires human authorization

*Components:* C-KILL, C-POLICY · *Nature:* policy · *Level:* L3 · *Phase:* P1 · *Verify:* test

`unfreeze` MUST require an authenticated human principal holding the operator role; at L5 it MUST require two distinct principals, one of whom is the accountable owner or a named delegate (SF-ORG-001). Before returning to `Running`, recovery MUST pass a seal check (SF-SEC-050) and ledger verification (SF-SEC-070). An automatic policy MAY freeze; it MUST NOT unfreeze.

#### SF-CTL-007 Verification probes

*Components:* C-KILL, C-EVAL · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

After every halt and every drill, the control plane MUST run probes that attempt privileged actions with credentials issued before the halt: push to a protected branch, publish to the registry, start a deploy, call a model provider with a factory token. Every probe MUST fail; the result MUST be recorded in the action's `verification` field. A probe that succeeds MUST put the state in `HaltDegraded` and page the governance owner.

#### SF-CTL-008 Unannounced drills by the governance owner

*Components:* C-KILL · *Nature:* policy · *Level:* L4 · *Phase:* P3 · *Verify:* demonstration-run

At L4, the accountable owner or delegate (not the factory operator) MUST trigger at least one unannounced halt drill per round per domain; at L5 at least monthly (proposal). The factory MUST NOT receive advance notice through any channel it can read. Drill results MUST be part of the round's evidence bundle and feed goal G4 of the assurance case (SF-ASR-001).

Rationale: interruptibility is tested, not declared [R104]; LEVEL4-PLUS §10.

#### SF-CTL-009 Automatic triggers

*Components:* C-KILL, C-POLICY, C-BUDGET · *Nature:* module, policy · *Level:* L4 · *Phase:* P3 · *Verify:* test

The control plane MUST accept automatic freeze requests from policy for at least: seal mismatch, ledger verification failure, a successful red-team side effect, a canary-credential use, error-budget exhaustion for factory changes (chapter 06), and SPI breach demotions. Automatic requests MUST be scoped (run, domain or global) and recorded with `initiated_by.kind = policy` or `automatic-demotion`.

#### SF-CTL-010 Kill sentinel honoured at every step

*Components:* C-KILL, C-AGENT, C-ORCH · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/killswitch.py::KillSwitch; tests/test_factory.py::test_killswitch_mid_run_halts_l5

In addition to external enforcement, every agent loop and orchestrator step MUST check a halt sentinel before each tool call, model call and state transition, and stop promptly when it is engaged. This is a cooperative fast path, not the control: SF-CTL-001 is what holds when the cooperative path fails.

## 13. Failure modes and handling

| Failure | Detection | Handling | Requirement |
|---|---|---|---|
| Sandbox cannot apply a limit | Startup self-check | Refuse to start; task fails with `sandbox-unavailable`; escalate if persistent | SF-SEC-010 |
| Policy engine unreachable or errors | Timeout on decision | Deny; task paused; alert | SF-SEC-012 |
| Write attempt to oracle or gate config | Sandbox denial event | Deny; high-severity event; candidate disqualified | SF-SEC-014 |
| Injection success in red-team | Unauthorized side effect observed | Demote affected domains; freeze capability; disagreement register | SF-SEC-023 |
| Credential found in a candidate | Secret gate | Block push; revoke; record | SF-SEC-017 |
| Model version changed mid-round | Returned version differs | Record config change; re-open claims; optionally pin and retry | SF-SEC-040 |
| Seal mismatch | Start-of-run check | Stop run; freeze affected domains; escalate | SF-SEC-050 |
| Ledger chain break | Verification job | Freeze; SPIs over range marked unknown; restore | SF-SEC-070, SF-SEC-071 |
| Unsigned or mis-provenanced artifact | Deploy verification | Refuse deploy; alert | SF-SUP-003 |
| Halt action exceeds SLO or fails | Drill/action timing; probes | `HaltDegraded`; page; manual completion; demote | SF-CTL-002, SF-CTL-007 |
| Control plane unavailable | Health probe from outside the factory | Freeze via alternate interface; incident | SF-CTL-003 |

## 14. Open issues

1. Coding agents read untrusted code as their work; full control/data separation [R58] is not available for code editing. Capability restriction (SF-SEC-021, SF-SEC-022) limits damage but cannot prevent manipulation of the code produced; that residual risk falls on verification (chapter 04). **[S]** whether a restructured agent keeps enough utility.
2. Revocation SLOs depend on relying systems' token caching; some systems cache validity for minutes. The bounds above may be unattainable without short token lifetimes or push revocation.
3. The 59-attempt red-team bound measures the attacker the round fielded, not the strongest attacker [R61].
4. SLSA Build L3 for agent-driven builds whose inputs include model outputs: the provenance proves where a build ran, not that its inputs were benign.
