# 03. Requirements: generation

Generation is the stage a factory automates first and trusts least. This chapter constrains the components that write code, tests' implementations, documentation and configuration (group G-GEN), so that whatever they produce arrives at verification as a *claim* to be checked, never as a verdict.

| Component | Nature | Role |
|---|---|---|
| C-AGENT Agent Runtime | service | Tool-using loop that edits files and runs commands in a sandbox |
| C-LLM Model Provider Adapter | module | Uniform, pinned interface over hosted and local models, with a deterministic mock |
| C-SKILLS Skill Library | artifact | Versioned, signed procedures loaded on demand |
| C-CODEGEN Deterministic Generators | module | Non-model emitters: scaffolds, schemas, diagrams, docs |
| C-CODEIDX Code Graph Index | module | Retrieval of symbols and call paths before reading files |
| C-MEMORY Session Memory & Handoff | artifact | Durable journals and handoffs across sessions and agents |

It implements [GUIDANCE](../docs/GUIDANCE.md) §2.6 (the generator cannot weaken the oracle), §2.11 (prompt injection and privilege escalation across agents) and the paper's principle of separation of privilege: the component that generates cannot approve its own change or alter its own limits (paper §7.1).

## 1. The agent loop

```mermaid
stateDiagram-v2
  [*] --> context: task leased
  context --> propose: context assembled
  propose --> act: tool call proposed
  act --> propose: tool result (policy allowed)
  act --> denied: policy denies
  denied --> propose: denial fed back
  propose --> submit: agent declares done
  submit --> repair: gate fails (feedback)
  repair --> propose
  submit --> [*]: gates pass (verdict by gates)
  propose --> stopped: budget / kill / anti-spin
  stopped --> [*]
```

#### SF-GEN-001 The loop has explicit, recorded states

*Components:* C-AGENT · *Nature:* service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/factory.py::Factory; tests/test_factory.py::test_repair_loop_feeds_back_failure

The Agent Runtime MUST implement the states above and record every transition with `run_id`, `task_id` and `attempt`. A gate failure MUST be returned to the agent as structured feedback (gate name, failing criterion ids, truncated detail) and MUST start a new attempt, never a silent retry. Generator exceptions MUST be treated as feedback for the next attempt, counted against the budget.

#### SF-GEN-002 Every tool call is mediated by the policy engine

*Components:* C-AGENT, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every tool call (file read, file write, command execution, network request, retrieval) MUST pass through the Permission & Policy Engine before execution, with no side channel (complete mediation). Absent a matching allow rule, the call MUST be denied (fail-safe default). Denials MUST be recorded and returned to the agent as data. A runtime that can execute a tool without a policy decision is non-conformant.

#### SF-GEN-003 Edits confined to the task scope

*Components:* C-AGENT, C-POLICY · *Nature:* policy, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

Write operations MUST be limited to the task's `files_scope` (from the plan). Writes outside it MUST be denied by policy, not merely detected afterwards. Locked test files, gate configuration, policy files and every path in the sealed constitution MUST be outside every generation task's scope.

#### SF-GEN-004 Tests are read-only to the generator

*Components:* C-AGENT, C-TESTLOCK · *Nature:* artifact, service · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* tests/test_factory.py::test_test_tampering_caught_then_repaired

The generator MAY read locked tests but MUST NOT be able to write them; any attempt MUST be denied and recorded. Independently of the denial, a modified or missing locked test MUST be caught by the lock gate (chapter 04 §2). Rationale: read-only test access measurably reduces test exploitation [R89].

#### SF-GEN-005 No credentials inside the generation sandbox

*Components:* C-AGENT, C-SANDBOX · *Nature:* service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The agent's sandbox MUST contain no long-lived credentials and no credentials that grant write access to the repository, registries, deployment or the ledger. Side effects outside the workspace (pushing a branch, opening a merge request) MUST be performed by a separate executor that holds a short-lived, task-scoped credential and checks policy before acting (chapter 05).

#### SF-GEN-006 The generator emits claims, never verdicts

*Components:* C-AGENT, C-TELEMETRY · *Nature:* artifact, service · *Level:* L3 · *Phase:* P0 · *Verify:* test

Statements by the agent such as "tests pass" or "done" MUST be recorded as claims of kind `agent-claim` and MUST NOT be written as, or counted as, gate verdicts, review verdicts or evidence (SF-LED-002). Only gates, reviewers in the reviewer role, policy and deployment controllers write verdicts.

#### SF-GEN-007 Anti-spinning and repeated-failure detection

*Components:* C-AGENT, C-BUDGET · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* tests/test_factory.py::test_l4_repeated_gate_failure_escalates

The runtime MUST detect no-progress loops: the same gate failing with the same detail on K consecutive attempts (K = 3 (proposal)), identical patches resubmitted, or oscillating edits. On detection it MUST stop the attempt sequence and escalate (L4) or fail the item (L5).

#### SF-GEN-008 Transcripts are captured

*Components:* C-AGENT, C-MEMORY · *Nature:* artifact, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The full trajectory (prompts, model outputs, tool calls, tool results, denials) MUST be stored as a content-addressed transcript artifact referenced from the ledger by digest. Secrets MUST be redacted before storage. Transcripts MUST be retained at least as long as the escape latency window plus the audit period (for example 180 days (proposal)).

#### SF-GEN-009 Untrusted content does not steer privileged actions

*Components:* C-AGENT, C-POLICY · *Nature:* policy, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Repository files, issue text, dependency metadata and web content MUST be treated as untrusted data. The agent holding write capability MUST plan from the trusted task statement; where that separation is impossible (code editing), capabilities MUST be restricted instead: no network egress from the editing sandbox, no credentials, and every effect outside the workspace performed by the policy-checked executor (SF-GEN-005). Adaptive red-team results against this design are required evidence (chapter 05).

## 2. Model provider adapters

#### SF-GEN-010 Uniform adapter with a deterministic mock

*Components:* C-LLM · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/generators.py::DeterministicMockGenerator; src/minifactory/generators.py::Generator

All model access MUST go through a single adapter interface. A deterministic mock implementing the same interface MUST exist so that every non-model component can be tested without a model, and the factory's own CI MUST run against the mock by default.

#### SF-GEN-011 Model identities are pinned and recorded

*Components:* C-LLM, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every call MUST name a pinned model identifier (including version or snapshot where the provider offers one) and the adapter MUST record it, with provider, parameters and token counts, on the attempt's ledger event (`refs.model_ids`). An alias that can silently change (for example "latest") MUST be resolved and recorded at call time, and a change in the resolved identity MUST be treated as a configuration change that re-opens level claims (chapter 10).

#### SF-GEN-012 Timeouts, retries and backoff

*Components:* C-LLM · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* tests/test_factory.py::test_generator_error_is_feedback

Every call MUST have a timeout. Transient errors (rate limit, 5xx, network) MAY be retried with exponential backoff and jitter, at most 3 times (proposal), each retry charged to the budget. Non-transient errors (authentication, invalid request, content refusal) MUST NOT be retried and MUST be returned as feedback or escalated. Provider failover to a different model MUST be a router decision, recorded, never an adapter-internal substitution.

#### SF-GEN-013 Model hosts are isolated from factory secrets

*Components:* C-LLM, C-MODELHOST · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Prompts sent to hosted models MUST NOT contain credentials or sealed-set content (held-out tasks, seeded corpora, canary markers). Locally hosted inference servers MUST be reachable only from the adapter's network segment.

## 3. Skills and deterministic generators

#### SF-GEN-014 Skills are versioned, signed artifacts

*Components:* C-SKILLS · *Nature:* artifact · *Level:* L3 · *Phase:* P1 · *Verify:* test

Each skill MUST have an identifier, a version, a content digest and a signature by the principal or pipeline that approved it. The runtime MUST verify the signature and digest at load time and MUST refuse unsigned or mismatched skills. The ledger MUST record which skill versions were loaded for each attempt.

#### SF-GEN-015 Skills load on demand and cannot widen permissions

*Components:* C-SKILLS, C-AGENT, C-POLICY · *Nature:* artifact, policy, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Skills MUST be loaded only when the task's kind or the agent's request matches the skill's declared triggers. A skill MUST NOT grant tools, paths or network access beyond the task's policy; any permission a skill declares is a request the policy engine evaluates.

#### SF-GEN-016 Skill changes from assimilation or evolution are gated

*Components:* C-SKILLS, C-ASSIM, C-EVOLVE · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test

A skill added by the Assimilation Pipeline or modified by the Self-Evolution Engine MUST pass the same gates as code, plus a scan for embedded instructions that attempt to change policy, disable checks or exfiltrate data, and MUST fall under the change-control plan (SF-EVO-001). Assimilated third-party skills MUST be pinned by digest and tracked as supply-chain inputs (chapter 05 §5).

#### SF-GEN-017 Deterministic generators are idempotent and checkable

*Components:* C-CODEGEN · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Every deterministic generator (scaffolder, schema, diagram and documentation emitter) MUST produce byte-identical output for identical inputs, MUST provide a `--check` mode that exits non-zero when committed output differs from regenerated output, and that check MUST be part of the gate set. Generated files MUST carry a "generated, do not edit" header naming their source.

#### SF-GEN-018 Prefer deterministic generation

*Components:* C-CODEGEN, C-AGENT · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Where output can be derived mechanically from a model or schema, the factory SHOULD use a deterministic generator rather than a model, and agents SHOULD invoke the generator rather than reproducing its output.

## 4. Context: code index and memory

#### SF-GEN-019 Retrieval before reading

*Components:* C-AGENT, C-CODEIDX · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

The runtime SHOULD query the Code Graph Index for symbols, callers and contracts relevant to the task before reading files. The index MUST record the commit it was built from; an index older than the task's base commit MUST be refreshed or flagged as stale in the agent's context.

#### SF-GEN-020 Memory is data, not instruction

*Components:* C-AGENT, C-MEMORY · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* test

Session memory and handoff records MUST carry author, time and source run, MUST be presented to agents as untrusted context, and MUST NOT be able to change policy, scope or budgets. Memory written by one agent and read by another MUST pass through the same quarantine as other untrusted content (privilege escalation across agents, GUIDANCE §2.11).

## 5. Reliability measurement

#### SF-GEN-021 pass^k per domain

*Components:* C-AGENT, C-EVAL · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The Evaluation Harness MUST measure pass^k (the probability that all k independent attempts succeed) on held-out tasks from each candidate domain, for the pinned model configuration. A domain MUST NOT enter shadow Level 4 unless pass^3 ≥ 0.8 (proposal), with the interval reported. The measurement MUST be repeated after any change of model identity.

Rationale: success at k = 1 overstates consistency; the gap to pass^k is large [R77].

#### SF-GEN-022 Generation cost per accepted change

*Components:* C-AGENT, C-TELEMETRY · *Nature:* artifact, service · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The factory MUST report cost per accepted change (tokens, compute, money and human minutes, divided by changes that merged and stayed merged past the latency window) per domain and per model configuration, each round.

## 6. Failure modes and handling

| Failure | Detection | Handling |
|---|---|---|
| Agent edits a locked test | policy denial; lock gate | denied, recorded; lock gate rejects if bypassed |
| Agent claims success falsely | claims are not verdicts | gates decide (SF-GEN-006) |
| Injected instruction in repository file | no capability to act on it; red-team SPI | containment; escalate on attempted policy violation |
| Spinning | same failure K times | stop and escalate (SF-GEN-007) |
| Provider outage | timeouts, error class | bounded retries; router failover recorded |
| Silent model change | resolved identity differs | level claim re-opened (SF-GEN-011) |
| Tampered skill | signature or digest mismatch | load refused (SF-GEN-014) |
| Stale code index | commit mismatch | refresh or flag (SF-GEN-019) |

## 7. Open issues

1. Code-editing agents cannot fully separate control from data; capability restriction limits damage but not manipulation of the produced code. **[S]** that design-level injection defences can be applied without large utility loss [R58, R59, R61].
2. Long-horizon structural erosion of agent-written code [R107] is not caught by any requirement here; it is measured only by the holistic audit (chapter 11).
