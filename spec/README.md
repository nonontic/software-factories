# Software factory build specification

*Status: draft 0.1, December 2026. Normative where marked; every numeric threshold is a design proposal unless it is marked otherwise. Nothing in this specification has been demonstrated at Level 4 or Level 5; see "Status" below.*

This directory is an implementable specification for an autonomous software factory: a system that turns intent into verified, released software, and that may be trusted to do so with less human involvement as it produces evidence that it deserves the trust. It turns the argument of the paper ([`paper/software-factories.md`](../paper/software-factories.md)), the canonical component model ([`model/components.json`](../model/components.json)), the research note on operating above Level 4 ([`research/LEVEL4-PLUS.md`](../research/LEVEL4-PLUS.md)) and the review lessons ([`docs/GUIDANCE.md`](../docs/GUIDANCE.md)) into numbered requirements, data contracts and a build plan.

The specification's central position is the paper's: **a factory is a verification machine that happens to generate.** Most requirements here are about oracles, evidence, containment and governance, not about generation.

## 1. Scope

In scope:

- the components of the reference architecture (39 components in nine groups) and the requirements each must meet at Levels 3, 4 and 5;
- the data contracts between components, as JSON Schema 2020-12 documents in [`schemas/`](schemas/);
- the threat model, the control plane, the evidence ledger and the assurance case by which a level is claimed;
- the evaluation protocol that would test the factory on real models and real repositories;
- a phased build plan from a minimum viable factory to a Level 5 domain.

Out of scope:

- Levels 1 and 2. They need no factory; the specification starts where a pipeline exists.
- Choice of programming language, model vendor, cloud, CI product or policy engine. Requirements name capabilities, not products. Where a standard is cited (SLSA, in-toto, GSN, SACM, OPA-style policy-as-code) it is cited as a pattern the implementation MUST match in substance, not a product it must buy.
- Safety-critical and security-critical product domains at Level 5. Paper §12 excludes them; so does this specification (SF-GOV-004).

## 2. Audience

| Reader | Start with | Then |
|---|---|---|
| Engineer building a factory | [01](01-architecture.md), [12](12-build-plan.md) | the requirement chapters for the phase you are in; [09](09-interfaces.md) |
| Security reviewer | [05](05-requirements-safety-security.md) | [01](01-architecture.md) §6 (trust boundaries), [07](07-requirements-knowledge-provenance.md) |
| Assessor or auditor | [10](10-assurance-and-promotion.md) | [13](13-traceability.md), [`model/RUBRIC.md`](../model/RUBRIC.md) |
| Accountable owner, governance board | [08](08-requirements-governance.md) | [10](10-assurance-and-promotion.md) §3, [06](06-requirements-release-operations.md) §5 |
| Researcher | [11](11-evaluation-protocol.md) | [04](04-requirements-verification.md) |

## 3. Conformance classes

Conformance is claimed **per domain**, never for an estate. A *domain* is a bounded class of work with a shared risk profile, for example "dependency updates in service A" or "test additions in repository B" ([R1]-style scoping; see the glossary).

| Class | Meaning | Requires |
|---|---|---|
| **Conformant-L3** (domain *D*) | A supervised spec-to-ship pipeline whose machine gates discriminate; humans approve spec, merge and release. | Every requirement tagged `L3` that applies to the components deployed for *D*, verified by its stated method; an assurance case (chapter 10) for L3 whose solution nodes evaluate true over the current round. |
| **Conformant-L4** (domain *D*) | Exception-based operation: policy merges, canary deploys with automatic rollback, humans handle escalations. | Conformant-L3 for *D*; every requirement tagged `L4`; operating SPIs of chapter 10 §4 met for the current round; a human-signed promotion record. |
| **Conformant-L5** (domain *D*) | No human in the production loop for *D*; humans hold charter, policy, objective validation and the halt right. | Conformant-L4 for *D* sustained per chapter 10; every requirement tagged `L5`; charter signed by a named accountable owner; human-signed promotion record. |

Rules that apply to every class:

1. **Cumulative.** A requirement tagged `L3` applies at L3, L4 and L5. A requirement tagged `L4` applies at L4 and L5.
2. **Weakest mandatory gate.** A domain's level is the minimum over its mandatory stages (intent-spec, planning, generation, verification, merge, release-deploy). A conformance claim names the limiting stage(s). An average is never a level ([GUIDANCE §2.1](../docs/GUIDANCE.md)).
3. **Evidence, not architecture.** A requirement verified by `demonstration-run` is met only by ledger records from a run on real work (evidence grade E2 or better, [`model/RUBRIC.md`](../model/RUBRIC.md)). A requirement verified by `test` needs at least E1, and is met at L4 and above only if the tested mechanism is also on the normal path (a capability not wired into the normal path does not count).
4. **Perishable.** A claim holds for a configuration: model identities, policy version, constitution hash, gate set. A change to any of them is a change that re-opens the claim (SF-ASR-006).
5. **Not applicable is explicit.** A requirement may be declared not applicable to a domain only in the domain's charter entry, with a reason, signed by the accountable owner. Silence is non-conformance.
6. **Regulatory caps win.** If law or contract requires a human signature at a stage, the domain is capped at L3 for that stage regardless of this specification (paper §12).

## 4. How to read

### 4.1 Requirement blocks

Every requirement has this form:

```
#### SF-VER-005 Kill-before-lock

*Components:* C-TESTSYN, C-TESTLOCK, C-EVAL · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test

Before a synthesized test is admitted to the lock it MUST ...
```

| Field | Meaning |
|---|---|
| ID | `SF-<AREA>-<NNN>`, stable. IDs are never reused; a withdrawn requirement keeps its heading with the statement "Withdrawn." |
| Components | Component IDs from [`model/components.json`](../model/components.json) that the requirement constrains. |
| Nature | The architectural natures of those components (service, module, artifact, policy, role). Checked against the model. |
| Level | The lowest conformance level at which the requirement applies (cumulative upward). |
| Phase | The build phase of chapter 12 in which it is first delivered: P0 minimum viable factory, P1 Conformant-L3, P2 instrumented/shadow L4, P3 operated L4, P4 shadow L5, P5 operated L5. |
| Verify | `test` (automated test in CI), `analysis` (statistical or structural analysis over ledger data or models), `inspection` (a person or independent agent checks an artifact against a checklist), `demonstration-run` (a recorded factory run or drill on real work). |
| Sample | Optional: a module or test in [`sample/`](../sample/) that exercises the mechanism today. It shows the mechanism exists; it does not demonstrate the requirement at its level. |

Keywords MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in RFC 2119 and RFC 8174 when in capitals.

Area prefixes:

| Prefix | Chapter | Area |
|---|---|---|
| SF-ARC | 01 | Architecture, deployment, substrate |
| SF-INT, SF-PLN | 02 | Intent and specification; planning and orchestration |
| SF-GEN | 03 | Generation |
| SF-VER | 04 | Verification and assurance |
| SF-SEC, SF-SUP, SF-CTL | 05 | Safety and security; supply chain; control plane |
| SF-REL, SF-OPS | 06 | Release and integration; operations |
| SF-KNW, SF-LED | 07 | Knowledge and versioning; ledger and provenance |
| SF-GOV, SF-ORG, SF-EVO | 08 | Technical governance; organizational governance; self-evolution |
| SF-IFC | 09 | Interfaces and data contracts |
| SF-ASR | 10 | Assurance and promotion |
| SF-EVL | 11 | Evaluation protocol |

### 4.2 Labels on claims

Following [GUIDANCE §2.15](../docs/GUIDANCE.md), statements outside requirement blocks are labelled where it matters: **[D]** demonstrated in the literature or in this repository (with a pointer), **[P]** plausible design proposal, **[S]** speculative. Citations `[R#]` refer to the numbered list in [`research/REFERENCES.md`](../research/REFERENCES.md).

### 4.3 Thresholds

Numbers marked **(proposal)** are design values derived from the statistics in [`research/LEVEL4-PLUS.md`](../research/LEVEL4-PLUS.md) §3 and §12. An adopting organization MAY change them, but MUST fix them in the sealed constitution before the round they govern begins (SF-GOV-010). Changing a threshold after seeing the round's data is a seal violation.

## 5. Document map

| File | Content |
|---|---|
| [00-glossary.md](00-glossary.md) | Terms |
| [01-architecture.md](01-architecture.md) | Natures, minimum viable factory, deployment views, governance split, trust boundaries |
| [02-requirements-intent-planning.md](02-requirements-intent-planning.md) | Intake, specification gate, contracts, planner, orchestrator, router, budgets |
| [03-requirements-generation.md](03-requirements-generation.md) | Agent runtime, provider adapters, skills, deterministic generators |
| [04-requirements-verification.md](04-requirements-verification.md) | Oracle provenance, test lock, mutation adequacy, gates, independence, false-pass measurement |
| [05-requirements-safety-security.md](05-requirements-safety-security.md) | Threat model (STRIDE per boundary), sandbox, supply chain, credentials, prompt injection, control plane |
| [06-requirements-release-operations.md](06-requirements-release-operations.md) | Merge, CI, packaging, canary, rollback, reversibility, error budgets |
| [07-requirements-knowledge-provenance.md](07-requirements-knowledge-provenance.md) | Joint versioning, ledger, consistency semantics, ontology and graph |
| [08-requirements-governance.md](08-requirements-governance.md) | Risk vector, prohibitions, policy-as-code, separation of duties, charter, objective validation, self-evolution control |
| [09-interfaces.md](09-interfaces.md) | Data contracts; [`schemas/`](schemas/) and [`schemas/examples/`](schemas/examples/) |
| [10-assurance-and-promotion.md](10-assurance-and-promotion.md) | Level claims as assurance cases; promotion and demotion; raters |
| [11-evaluation-protocol.md](11-evaluation-protocol.md) | Real-model, real-repository benchmark design |
| [12-build-plan.md](12-build-plan.md) | Phases P0 to P5 with deliverables and exit criteria |
| [13-traceability.md](13-traceability.md) | Generated matrix: requirement, component, sample, evidence type |

## 6. Checking the specification

`scripts/verify.sh` runs the step "spec schemas and traceability":

    uv run --quiet --with jsonschema python scripts/check_spec.py

It validates every schema as JSON Schema 2020-12, validates every example (and checks that every deliberately invalid example is rejected), checks that requirement IDs are unique and well formed, that they reference real component IDs with the right natures, that every component has at least one requirement, that every referenced requirement exists, that sample references resolve, and that the generated traceability matrix is current. Regenerate the matrix with `python3 scripts/gen_traceability.py`.

## 7. Status

| Item | Status |
|---|---|
| Requirements | Draft. Not reviewed by an independent party. |
| Schemas | Draft 0.1; validated mechanically; not yet used by a running factory. |
| Reference implementation | [`sample/`](../sample/) exercises a subset of L3 mechanisms with tests (E1). It is a teaching artefact, not a conformant factory; its sandbox is not a security boundary. |
| Level 4 and 5 requirements | **[P]/[S]**: derived from literature and analysis, not demonstrated for any software factory. |
| Evaluation protocol (chapter 11) | Designed, not run. |
| Thresholds | Proposals (see §4.3). |
