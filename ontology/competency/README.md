# Competency questions: what the BFO tiers buy

A small assurance case (`example_assurance_case.ttl`) plus SPARQL questions whose answers depend on the upper and mid tiers. `scripts/competency.py` loads tiers 1-4, `instances.ttl` and the example, runs every `cq*.rq`, and compares the rows with `expected.json`. It exits nonzero on any mismatch. Run it with:

    uv run --quiet --with rdflib --with pyshacl python scripts/competency.py

The example: a policy (directive ICE) governs `C-PLANNER` and `C-GATES`. Three acceptance criteria (directive) derive from it; each test (directive) carries `sf:hasOracleProvenance` to its criterion and an `sf:expectedOutcome`. Two executions of the gate (`sf:GateExecution`, a process) run at different times, one passing and one failing. Their evidence records (descriptive ICE) point at the execution that produced them and the criterion they report on. Three claims ("component X conforms to policy P") are supported by evidence, one of which has no recorded execution behind it.

Path to BFO of the new classes: `sf:AcceptanceCriterion`, `sf:VerificationTest` -> `mid:Specification` -> `mid:DirectiveICE` -> ICE -> generically dependent continuant. `sf:EvidenceRecord` -> `mid:LogRecord` -> `mid:DescriptiveICE` -> same. `sf:AssuranceClaim` -> `mid:DescriptiveICE`. `sf:GateExecution` -> `mid:PlannedProcess` -> `mid:Act` -> BFO process -> occurrent. Gates are `sf:FactoryComponent` -> independent continuant. The validator checks that every tier-3 class reaches BFO.

## CQ1: components versus executions (`cq1a`, `cq1b`, `cq1c`)

Question: which gates exist, and which gate executions failed in March 2026?

Flat-schema failure: with one `Gate` table that has a `status` column, "which gates exist" returns a gate once per run (or, with a join, only gates that have run), and "the gate failed" is stored as a property of the gate. The gate is then both passing and failing, and a gate that has never run vanishes. The BFO split keeps the gate (continuant, persists) apart from each run (process, has a start time and ends). `cq1a` returns only `C-GATES` and no run; `cq1b` returns only `run-2`; `cq1c` asserts that no individual is typed both continuant and occurrent (tier 1 declares the two classes disjoint).

Queries: `cq1a_gates.rq`, `cq1b_failed_runs.rq`, `cq1c_disjoint_check.rq`.

## CQ2: directive versus descriptive (`cq2`)

Question: which acceptance criteria have no descriptive evidence record of a pass?

Flat-schema failure: a single `requirements` table with `criterion`, `expected` and `result` columns, or an untyped "has outcome" link, cannot tell what should happen from what did happen. `test-2` states `expectedOutcome "pass"` for AC-2 but never ran. A query for "criteria linked to a pass" counts it as supported and reports AC-2 as covered. Because tests are `DirectiveICE` and evidence is `DescriptiveICE`, the query requires a descriptive record that was produced by an execution and reports a pass. The answer is AC-2 (never evidenced) and AC-3 (evidence reports a failure).

Query: `cq2_unsupported_criteria.rq`.

## CQ3: traceability (`cq3a`, `cq3b`)

Question: show the chain policy -> governed component -> verification execution -> evidence -> claim, and find claims whose chain is broken.

Flat-schema failure: if evidence is a row with a free-text `source` and a `claim_id` foreign key, nothing forces the run to exist, to have verified the claimed component, or to concern a criterion of the claimed policy. An orphan screenshot (`ev-3`) supports `claim-2` as well as a real run supports `claim-1`. Typed relations make each hop checkable. `cq3a` returns two full chains (`claim-1` with a pass, `claim-3` with a fail, so the outcome is visible and not hidden). `cq3b` returns `claim-2`, which has no execution behind its evidence.

Queries: `cq3a_chain.rq`, `cq3b_broken_claims.rq`.
