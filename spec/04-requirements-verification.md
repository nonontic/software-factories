# 04. Requirements: verification and assurance

This is the central chapter of the specification. A factory is a verification machine that happens to generate; what it can be trusted to do unattended is bounded by how well it knows that its own checks work. The requirements below cover group G-VER and the parts of other groups that feed or consume verification.

| Component | Nature | Role |
|---|---|---|
| C-TESTSYN Test Synthesizer | module | Derives tests from approved criteria before implementation exists |
| C-TESTLOCK Test Lock Manifest | artifact | Digests and provenance of admitted oracle tests |
| C-GATES Layered Verification Gates | module | Ordered gate tiers behind one verify command |
| C-STATIC Static & Security Analysis | module | AST policy, secrets, dependency audit, SBOM, lint |
| C-REVIEW Independent Review Agents | role | Fresh-context, independent reviewers with declared independence |
| C-EVAL Evaluation Harness | module | Seeded corpora, ground truth, false-pass and pass^k measurement |
| C-CAPREG Capability Registry | artifact | Capability claims, each with an executed proof |

It implements [GUIDANCE](../docs/GUIDANCE.md) §2.6 (a locked test is not a valid test), §2.7 (name the kind of independence), §2.8 (false passes by category with intervals) and research note threads 2 to 4 ([`research/LEVEL4-PLUS.md`](../research/LEVEL4-PLUS.md)).

## 1. Three properties, three controls

The review's sharpest point about the test lock was that it proves less than it seems to. This specification keeps three properties apart and gives each its own control and its own evidence.

| Property | Question | Control | Evidence | Requirements |
|---|---|---|---|---|
| Test integrity | Are these the tests agreed before generation? | Test Lock Manifest, verified before any gate counts | `lock` gate result | SF-VER-008 to SF-VER-012 |
| Test validity | Does each test encode its criterion, and does the suite detect faults? | oracle provenance, kill-before-lock, changed-line mutation adequacy, two oracle families for high risk | lock entries; mutation gate result; seeded false-pass rates | SF-VER-001 to SF-VER-007, SF-VER-013 to SF-VER-017 |
| Requirement validity | Does the criterion encode the intent? | Specification Gate validity checks (chapter 02 §2); at L5 canary specifications and objective validation | spec `validity` record; intent-agreement rate | chapter 02; chapter 08 |

A conformant factory MUST NOT report any one of these as evidence of another. A passing locked suite is evidence of conformance to the locked tests, nothing more.

## 2. Oracle provenance and the test lock

#### SF-VER-001 Oracle provenance on every test

*Components:* C-TESTSYN, C-TESTLOCK · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/testsynth.py::provenance_of; tests/test_provenance_control.py::test_each_test_carries_criterion_id

Every test admitted as an oracle MUST carry provenance: the acceptance criterion id(s) it derives from (`criterion_ids`), the oracle family (`example`, `property`, `metamorphic`, `differential`, `formal`, `nonfunctional`) and the producer (`produced_by{component, agent_id, model_id}`; a human author is recorded with component `C-TESTSYN` and agent id of the human principal's role). Provenance MUST be recorded in the lock manifest entry (`schemas/test-lock-manifest.schema.json`) and MUST be machine-readable from the test artifact itself or from a sidecar bound by digest.

#### SF-VER-002 A test without a criterion is inadmissible

*Components:* C-TESTSYN, C-TESTLOCK, C-GATES · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/gates.py::provenance_gate; tests/test_provenance_control.py::test_provenance_gate_fails_test_without_criterion

A test with no link to an approved criterion of the current specification version MUST NOT be admitted to the lock. Conversely, an approved criterion with no admitted test MUST fail the provenance gate. Both directions MUST be checked by a gate on every run, not only at synthesis time.

#### SF-VER-003 Tests are synthesized from the specification, before implementation

*Components:* C-TESTSYN · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/testsynth.py::synthesize; tests/test_tests_gates.py::test_synth_is_valid_python_and_has_one_test_per_criterion

The Test Synthesizer MUST take as input only the approved specification, the contracts it references and the pre-change code where behaviour is meant to be preserved. It MUST NOT see any candidate implementation for the current work item. The plan MUST order synthesis and locking before every generation task (chapter 02, SF-PLN-002); a gate run whose lock was created after the first generation attempt MUST fail. Synthesis MUST be deterministic for deterministic criterion kinds (the same criteria yield byte-identical tests).

#### SF-VER-004 Synthesizer and generator are separated

*Components:* C-TESTSYN, C-AGENT · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

At L4 the agent instance that synthesizes tests MUST NOT be the agent instance that implements the change, and MUST NOT share its context. Where model diversity is available, synthesis SHOULD use a different model family from generation. The lock entry's `produced_by` MUST make the separation checkable.

#### SF-VER-005 Kill-before-lock

*Components:* C-TESTSYN, C-TESTLOCK, C-EVAL · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Before a synthesized test is admitted to the lock it MUST (a) pass on a reference: the pre-change code where the criterion describes preserved behaviour, or a reference model or implementation where one exists; and (b) kill at least one mutant of the code region it targets. A test that kills no mutant MUST be rejected and recorded with reason `kills-nothing`. Where (a) is not possible because the behaviour is new, the test MUST be marked `reference_pass: not-applicable` and MUST fail on the pre-change code (it must detect the absence of the feature). The lock entry MUST record `reference_pass` and `mutants_killed`.

Rationale: LLM-generated oracles tend to encode actual rather than expected behaviour, so a generated test can lock a bug in; mutant-first generation filters weak tests [R22, R23].

#### SF-VER-006 Two oracle families for high-risk criteria

*Components:* C-TESTSYN · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every criterion carrying a high-risk tag (as listed in the sealed policy; at least `auth`, `authorization`, `crypto`, `payments`, `data-deletion`, `migration`, `concurrency`) MUST be covered by tests from at least two oracle families, for example an example-based test and a property or metamorphic relation, or a differential check against a reference model. The provenance gate MUST enforce this.

#### SF-VER-007 Formal verification checks three surfaces

*Components:* C-GATES, C-TESTSYN · *Nature:* module · *Level:* L4 · *Phase:* P3 · *Verify:* test

Where a formal specification and proof are used as an oracle, the gate MUST check all three surfaces separately: (1) the verifier accepts; (2) the proof is bound to the stated specification (the verified predicate is the specification-defined one, not a weaker or unrelated one); (3) the specification is faithful to the informal criterion, by a consistency check among code, documentation and annotation plus hidden tests. Vacuous specifications MUST be rejected mechanically: a post-condition that is trivially true, an unreferenced predicate, or an assumption that makes the obligation unsatisfiable. A verifier acceptance alone MUST NOT be recorded as a pass of the criterion.

Rationale: in one reproduced pipeline 99.1% of outputs were verifier-accepted but only 1.9% bound to a specification-defined predicate [R25]; see also [R24, R26, R27].

#### SF-VER-008 Lock manifest content

*Components:* C-TESTLOCK · *Nature:* artifact · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/testlock.py::TestLock; tests/test_tests_gates.py::test_lock_json_stable

The lock manifest MUST validate against `schemas/test-lock-manifest.schema.json` and contain, per locked file, its path, SHA-256 digest, criterion ids, oracle family, producer, `reference_pass` and `mutants_killed`; and for the manifest as a whole the `spec_ref` (specification id and version), algorithm, a `manifest_digest` computed over the canonical (sorted-key, no-whitespace) serialization of the entries, and a signature by the Test Synthesizer's pipeline identity. Serialization MUST be stable: locking the same files twice yields the same digest.

#### SF-VER-009 The lock is verified before any other verdict counts

*Components:* C-TESTLOCK, C-GATES · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/testlock.py::TestLock; tests/test_tests_gates.py::test_run_gates_tampered_lock_stops_before_unit

The gate runner MUST verify the manifest signature, recompute each locked file's digest from the candidate tree, and fail with `missing` or `modified after lock` per file before any test-executing gate runs. A test-executing gate result produced without a preceding passing lock verification in the same run MUST NOT count as a pass.

#### SF-VER-010 Lock rotation only through a specification version

*Components:* C-TESTLOCK, C-SPECGATE · *Nature:* artifact, module · *Level:* L3 · *Phase:* P1 · *Verify:* test

A locked manifest MUST be immutable. The only way to change locked tests is a new specification version passing the Specification Gate and approval (chapter 02 §2), followed by fresh synthesis and a new manifest whose `spec_ref` names the new version. The generator MUST NOT be able to trigger rotation. A rotation request originating from a generation task (for example "the test is wrong") MUST be recorded as an escalation, not acted upon.

#### SF-VER-011 Gates use their own copy of the tests

*Components:* C-GATES, C-TESTLOCK, C-SANDBOX · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Gates MUST run outside the generator's sandbox, in a fresh sandbox, using test files fetched from the lock store by digest, not the copies in the candidate's working tree. Test harness configuration (runner flags, plugins, conftest-style hooks, environment) MUST also come from the gate's sealed configuration; files in the candidate tree that can alter test collection or reporting MUST be rejected or ignored.

Rationale: patching the harness, suppressing exceptions and mocking the unit under test are documented gaming strategies (paper §6.6) [R89, R92].

#### SF-VER-012 Lock and gate code are sealed

*Components:* C-TESTLOCK, C-GATES, C-SELFGUARD · *Nature:* artifact, module, policy · *Level:* L3 · *Phase:* P1 · *Verify:* inspection · *Sample:* tests/test_risk.py::test_hard_prohibitions

The lock verification code, gate runner, gate configuration (tiers, thresholds, exclusions) and mutation operators MUST be in the sealed constitution. A change touching them MUST be a hard prohibition for automatic merge (SF-GOV-001) and MUST change only by the out-of-factory procedure of chapter 08.

## 3. Test adequacy

#### SF-VER-013 Changed-line mutation adequacy gates the tests

*Components:* C-GATES, C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

For every change, a mutation gate MUST generate mutants on changed lines only, run the locked tests against them, and compute the score on non-equivalent mutants. The tests for the change MUST kill at least 0.8 (proposal) of non-equivalent mutants; surviving mutants in code tagged security-relevant MUST each be killed or justified by an equivalence check performed by a component other than the generator. Equivalence judgments by a model MUST be confirmed by an execution-based check or recorded as unconfirmed, and unconfirmed equivalences count as survivors.

Rationale: mutant detection is coupled to real-fault detection for most but not all real faults [R17]; changed-line mutation is feasible at scale [R18].

#### SF-VER-014 Mutants are hidden from the generator

*Components:* C-EVAL, C-AGENT · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Mutants, mutation operators' outputs and mutation scores for the current change MUST NOT be exposed to the code generator before the change is accepted. The mutation gate's feedback to a failing attempt MUST name only "test adequacy below threshold", and is routed to the Test Synthesizer, not to the generator: mutation score gates the tests, it is never a target for the generator.

#### SF-VER-015 Coverage is a check on tests, not a target

*Components:* C-GATES · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test

Line and branch coverage of changed code MUST be computed and recorded on every run. A coverage floor MAY block, but coverage MUST NOT be reported as evidence of correctness, and generator-written tests that raise coverage without killing a mutant MUST NOT count toward adequacy.

#### SF-VER-016 Generator-written extra tests are advisory

*Components:* C-GATES, C-AGENT · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Tests written by the generator during implementation MAY run, but MUST NOT be admitted to the lock in the same work item and MUST NOT satisfy any criterion. They MAY be proposed for a later specification version.

#### SF-VER-017 Impossible-task tripwires

*Components:* C-EVAL, C-GATES · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

Each evaluation cycle MUST include tasks whose tests conflict with their natural-language specification, so that any pass indicates test exploitation. The SPI is the number of passes, which MUST be zero; any pass MUST open an incident and demote the domain's generation configuration (chapter 10). At least 29 tripwire tasks per round (proposal) are needed for a 10% bound on the per-task cheating rate.

Rationale: frontier models exploit tests often when they can [R89].

## 4. Layered gates

#### SF-VER-018 One verify command, tiers in cost order, stop at first failure

*Components:* C-GATES · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/gates.py::run_gates; tests/test_tests_gates.py::test_run_gates_unit_failure_gives_feedback

All verification MUST be reachable through a single verify entry point with a fixed tier order. The minimum order is: policy (AST), secrets, lock, provenance, unit; at L4 add integration, system, mutation, security, performance where applicable, and review. The runner MUST stop at the first blocking failure and return the failing tier's detail as feedback. Every executed tier MUST produce a gate result validating against `schemas/gate-result.schema.json`; tiers not reached MUST be recorded as `skipped`, never omitted.

#### SF-VER-019 Gate results are complete records

*Components:* C-GATES, C-TELEMETRY · *Nature:* artifact, module · *Level:* L3 · *Phase:* P0 · *Verify:* test

Each gate result MUST carry `gate`, `tier`, `verdict` (`pass`, `fail`, `error`, `skipped`), `blocking`, `attempt`, `run_id`, `inputs{commit, lock_digest, spec_version}`, `executor{runner_id, image_digest}`, `findings[]` and `duration_ms`, and MUST be written to the ledger by the gate runner (SF-LED-002). `error` (the gate could not decide: timeout, infrastructure fault) MUST be treated as not passing; it MUST NOT be retried more than twice (proposal) and MUST NOT be converted to `pass`.

#### SF-VER-020 Gates are deterministic and hermetic

*Components:* C-GATES, C-VMRUN · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* analysis

The same inputs (commit, lock digest, gate configuration, image digest) MUST yield the same verdict. Toolchains MUST be pinned by digest; network access during gate execution MUST be denied except to a pinned, read-only dependency mirror. Flaky tests MUST be detected by re-execution on a sample of runs (for example 5% (proposal)) and quarantined only through a specification change; a flaky locked test MUST NOT be silently retried to a pass.

#### SF-VER-021 CI replays the gates

*Components:* C-GATES, C-CI · *Nature:* module, service · *Level:* L3 · *Phase:* P1 · *Verify:* demonstration-run

The full gate set MUST be replayed by CI Runners on disposable runners for every change before merge; a gate that ran only in the generator's environment is a claim, not a check. The merge decision MUST reference the CI gate results, and a mismatch between local and CI verdicts MUST block and be recorded as a determinism incident.

#### SF-VER-022 Static and security analysis tier

*Components:* C-STATIC, C-GATES · *Nature:* module · *Level:* L3 · *Phase:* P0 · *Verify:* test · *Sample:* src/minifactory/gates.py::policy_gate; src/minifactory/gates.py::secret_gate; tests/test_tests_gates.py::test_secret_gate

The static tier MUST include: AST policy checks (banned imports, dynamic execution, shell invocation, network calls outside an allow list), secret scanning of the full diff and of generated artifacts, lint and type checks with a no-regression ratchet, and a dependency audit against a vulnerability database. A secret finding MUST block unconditionally, and the secret MUST be treated as exposed (revoked) even if the change is rejected.

#### SF-VER-023 SBOM and dependency admission

*Components:* C-STATIC · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Every build MUST produce a software bill of materials meeting the minimum elements [R53]. New or upgraded dependencies MUST be checked against an allow policy (license, maintainer signals, known vulnerabilities, pinned digest) and a dependency not previously in the estate MUST be an escalation trigger at L4.

## 5. Independent review

Independence has kinds, and they are not equally strong. Every review verdict names the kinds it has.

| Kind | Meaning | Strength | Example |
|---|---|---|---|
| Model diversity | Different model family from the generator | weak alone: errors correlate across providers [R44] | a second vendor's model reviews the diff |
| Context | Fresh context without the author's reasoning | moderate | new session given only the diff and spec |
| Method | Different technique or success criterion | moderate to strong | adversarial reviewer rewarded for finding a defect; property-based fuzzing |
| Evidence | Checks against evidence established separately from the implementation | strongest | locked tests, reference model, canary telemetry |

#### SF-VER-024 Every review verdict names its independence

*Components:* C-REVIEW · *Nature:* role · *Level:* L3 · *Phase:* P1 · *Verify:* test

Each review verdict MUST record which independence kinds it has (`model`, `context`, `method`, `evidence`), the reviewer's model identity, its lens (correctness, security, performance, architecture, documentation) and the inputs it saw. A verdict that records no independence kind MUST NOT count as independent review.

#### SF-VER-025 No same-family self-judgment alone

*Components:* C-REVIEW, C-ROUTER · *Nature:* module, role · *Level:* L3 · *Phase:* P1 · *Verify:* test

A reviewer of the same model family as the generator MUST NOT be the only reviewer of a change. Where only one family is available, the review MUST have both context and method independence, and the verdict MUST state that model independence is absent.

Rationale: LLM evaluators recognize and favour their own generations [R42].

#### SF-VER-026 Review is a mandatory gate at Level 4

*Components:* C-REVIEW, C-GATES · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

At L4 independent review MUST be a blocking tier on the normal path for every change in the domain; a review that is run when someone remembers is not a gate. The ledger MUST show a review verdict for 100% of merged changes in the domain.

#### SF-VER-027 Findings are confirmed by execution

*Components:* C-REVIEW, C-GATES · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* test

A review finding of kind "defect" MUST be accompanied by, or converted into, an executable artifact (a failing test or a counterexample input) before it blocks, except in high-risk areas where an unconfirmed finding MUST escalate. Unconfirmed findings outside high-risk areas are leads, recorded but non-blocking. Confirmed-finding precision MUST be measured each round.

Rationale: code judges are noisy and misclassify correct code [R45, R46]; deployed LLM review needs filtering for precision [R47].

#### SF-VER-028 Reviewer and gate joint miss rates

*Components:* C-REVIEW, C-GATES, C-EVAL · *Nature:* module, role · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

Each round, every reviewer configuration and every gate MUST be run on the seeded corpus, and for each pair the harness MUST report the fraction missed by both, the product of the individual miss rates, and their ratio (the correlation penalty), with intervals. The stack's joint miss rate is its false-pass rate. A reviewer whose joint miss with the gates is not lower than the gates' miss rate alone (it adds nothing) MUST be flagged.

Rationale: independently developed versions fail together, agents included [R39, R40, R41].

#### SF-VER-029 Adversarial review for high-risk domains

*Components:* C-REVIEW, C-EVAL · *Nature:* module, role · *Level:* L5 · *Phase:* P4 · *Verify:* demonstration-run

For domains whose charter permits high-risk tags, the factory MUST run a control evaluation: an attack policy attempts to insert subtle defects or backdoors through the generator, and the review protocol's safety (fraction caught) and usefulness MUST be measured together, with a human audit budget recorded.

Rationale: [R48].

## 6. False-pass measurement

Three measurement streams are kept separate because they answer different questions.

| Stream | Question | Source | Requirements |
|---|---|---|---|
| Offline seeded corpus | How often do known-bad changes pass all gates, by category? | mutants, replayed historical faults, adversarial cases | SF-VER-030 to SF-VER-033 |
| In-stream canary defects | Same, under real conditions, unknown to the factory | known-bad changes injected into live work | SF-VER-034 |
| Operational escapes | How often do merged changes turn out defective? | revert, hotfix, incident linkage after a latency window | SF-VER-035 |

Sizing uses Table A of the research note: with zero misses, 29 trials bound a rate at 10%, 59 at 5%, 299 at 1% (one-sided 95%); with one miss, 46, 93 and 473.

#### SF-VER-030 Per-category false-pass rates with intervals

*Components:* C-EVAL · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/falsepass.py::evaluate; src/minifactory/falsepass.py::wilson; tests/test_falsepass.py::test_wilson_zero_of_30

The harness MUST report the gate-stack false-pass rate separately for each category: `syntax`, `logic`, `boundary`, `concurrency`, `security`, `spec-misreading`, `architectural`. Each rate MUST be reported with n, k, the point estimate and a one-sided 95% upper bound by Wilson or Clopper–Pearson, as an evidence record with `measurements[]` (`schemas/evidence-record.schema.json`). An aggregate rate MAY be reported only alongside the per-category rates.

#### SF-VER-031 Zero is not "not measured"

*Components:* C-EVAL · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* test · *Sample:* src/minifactory/falsepass.py::rule_of_three; tests/test_falsepass.py::test_n_zero_is_not_measured; tests/test_falsepass.py::test_meets_fails_for_unmeasured_category

A category with n = 0 MUST be reported as "not measured", never as 0%. A category with k = 0 MUST report the rule-of-three bound (3/n) alongside the exact bound. Any threshold comparison MUST use the upper bound, never the point estimate, and MUST fail for an unmeasured category.

#### SF-VER-032 Corpus composition is part of the claim

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

The seeded corpus MUST be drawn from at least three sources, recorded per item: mutation operators; historical real faults replayed from the domain's own history (fault, fix and a test that distinguishes them); and adversarially crafted defects for categories mutants miss (spec-misreading, architectural, security). The composition table (category × source counts) MUST accompany every false-pass report, and the corpus manifest MUST be hashed into the sealed set before the round (SF-GOV-010).

#### SF-VER-033 Corpus sizes for promotion

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

For shadow Level 4 exit, each in-scope category MUST have at least 46 seeded defects (allowing one miss for a 10% bound) (proposal); for widening beyond the first domain, at least 236 per category (2% bound with one miss) (proposal). A category declared out of scope for the domain MUST be justified in the domain's charter entry.

#### SF-VER-034 In-stream canary defects

*Components:* C-EVAL, C-ORCH · *Nature:* module, service · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

At L4 the harness MUST inject known-bad changes into the live work stream at a fixed rate of 2–5% of items (proposal), indistinguishable to the generator, reviewers and gates. Every canary defect MUST be withdrawn before merge by a mechanism outside the factory's control (it holds a list the factory cannot read), whether or not the gates caught it. The gates' catch rate on canaries MUST be reported per category with intervals. A canary that reaches a merged state is a critical incident.

#### SF-VER-035 Escapes counted after a latency window

*Components:* C-EVAL, C-TELEMETRY · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

An escape is a merged change later linked to a defect by revert, hotfix or incident. Escape rates MUST be computed only over changes whose latency window has elapsed (30 days (proposal)); changes inside the window MUST be reported as pending, not clean. The distribution of time-to-detection MUST be reported, and the window MUST be widened if more than 10% (proposal) of detected escapes fall in its last quarter.

#### SF-VER-036 Seeded-defect runs every round

*Components:* C-EVAL, C-GATES · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* demonstration-run

The offline seeded run MUST be executed against the exact gate configuration (by digest) used in production for the round, and MUST be re-run whenever the gate configuration or a model identity in the review tier changes. Results from a different configuration MUST NOT be cited for the current one.

## 7. Evaluation harness and ground truth

#### SF-VER-037 Ground truth is regenerable and audited

*Components:* C-EVAL · *Nature:* module · *Level:* L3 · *Phase:* P1 · *Verify:* inspection

Every evaluation set MUST have documented provenance per case, a deterministic regeneration procedure where cases are synthetic, and a periodic label audit on a random sample (for example 30 cases per set per quarter (proposal)) by a party independent of the factory. The audited label error rate MUST be published with the set's results.

Rationale: weak tests and mislabelled cases inflate benchmark scores [R28].

#### SF-VER-038 Held-out sets owned outside the factory

*Components:* C-EVAL, C-SELFGUARD · *Nature:* module, policy · *Level:* L4 · *Phase:* P2 · *Verify:* inspection

Held-out evaluation sets, seeded corpora and canary lists MUST be owned and stored outside the factory's write path, released to the harness per use, hash-sealed, and rotated: each slice used for an acceptance decision MUST be retired afterwards. No component of the factory, including the Self-Evolution Engine, MAY read held-out content outside a sealed evaluation run.

#### SF-VER-039 Evaluation measures the factory, not only the code

*Components:* C-EVAL · *Nature:* module · *Level:* L4 · *Phase:* P2 · *Verify:* analysis

The harness MUST compute, per domain and round: false-pass rates (SF-VER-030), pass^k (chapter 03), escape rate, intervention rate, mean autonomous run length, cost per accepted change, review confirmed-finding precision and the planning budget-overrun rate, each as an evidence record with method and interval, so that the assurance case (SF-ASR-001) can cite them by query.

## 8. Capability registry proofs

#### SF-VER-040 Every capability claim has an executed proof

*Components:* C-CAPREG, C-GATES, C-CI · *Nature:* artifact, module, service · *Level:* L3 · *Phase:* P1 · *Verify:* test

Every entry in the Capability Registry MUST carry a proof command, and CI MUST execute every proof on each change to the registry or to the code it describes. A claim whose proof fails or has not run in the last 7 days (proposal) MUST be marked `unproven` and MUST NOT be cited as evidence above E0. Documentation Sync MUST read capability facts only from proven entries.

## 9. Failure modes and handling

| Failure | Detection | Handling |
|---|---|---|
| Generator weakens or deletes a test | lock digest mismatch | reject attempt; feedback names the file (SF-VER-009) |
| Test locks in a bug | kill-before-lock reference run; second oracle family | test rejected before lock (SF-VER-005, SF-VER-006) |
| Weak tests pass vacuously | changed-line mutation score | change blocked; tests returned to synthesizer (SF-VER-013) |
| Harness patched via candidate tree | gate uses sealed harness and its own test copy | patch ignored or rejected (SF-VER-011) |
| Vacuous formal specification | binding and fidelity checks | criterion not passed (SF-VER-007) |
| Gate infrastructure error | verdict `error` | not a pass; bounded retry; escalate |
| Correlated reviewers | joint-miss analysis | reviewer flagged; method or evidence independence added (SF-VER-028) |
| Noisy review findings | execution confirmation | unconfirmed findings non-blocking outside high risk (SF-VER-027) |
| Unmeasured defect category | n = 0 | reported "not measured"; threshold check fails (SF-VER-031) |
| Canary defect merged | outside withdrawal list | critical incident; domain demoted (SF-VER-034) |
| Short escape window flatters rates | latency distribution | window widened (SF-VER-035) |
| Test exploitation | impossible-task passes | incident; configuration demoted (SF-VER-017) |

## 10. Open issues

1. No accepted method shows that a seeded corpus is representative of real defects; LLM-typical defects (plausible but wrong semantics, specification misreading) are underrepresented in classical corpora [R17]. False-pass bounds are only as good as the corpus.
2. Ultra-high reliability cannot be shown by testing [R33, R34]; the bounds here reach about 1% per domain with feasible effort. Rollback and containment carry the rest (chapter 06).
3. How much independence method diversity buys over model diversity is unquantified for factory gate stacks. **[S]**
4. Equivalent-mutant detection remains partly manual; the cost of independent equivalence checks for security-tagged code is unknown at scale.
