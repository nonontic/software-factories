# The five levels (reference card)

Defined in `model/components.json` (`levels`). Figure: `diagrams/out/01_levels_ladder.svg`.

| Level | Name | Human role | One-line definition |
|---|---|---|---|
| L1 | Assisted | Author | AI suggests (completion, chat); humans write, review, test and ship every change. |
| L2 | Delegated | Reviewer | Agents execute bounded tasks end to end in a workspace; a human reviews and merges every change. |
| L3 | Supervised Pipeline | Approver | A spec-to-ship pipeline with machine gates runs multi-step work; humans approve at defined gates (spec, merge, release). |
| L4 | Exception-Based | Exception handler | The factory runs unattended under policy; humans set intent, own policy, and handle escalations only. |
| L5 | Dark Factory | None in the loop | Lights-out from intent intake to deployment, operation and self-improvement; humans only set charter and can halt. |

## Stage by level: who is involved

`H` = a human decides, `h` = a human is consulted only on exception, `M` = machine decides. The `minifactory` column shows the approval stages enforced in `sample/src/minifactory/factory.py`.

| Stage | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|
| Intent and spec | H | H | H (spec sign-off) | H sets intent, machine gate checks | M (charter only) |
| Planning and task split | H | M proposes, H accepts | M | M | M |
| Code and test generation | H writes, AI suggests | M | M | M | M |
| Verification gates | H runs | M, H reads results | M | M | M |
| Repair loop | H | M within a task | M | M, escalate on repeated failure or budget | M |
| Merge | H | H | H | M by policy | M |
| Release and deploy | H | H | H | M by policy | M |
| Escalation handling | n/a | n/a | n/a | H (the main human job) | none; halt only |
| Halt (kill switch) | H | H | H | H | H |
| minifactory approvals | change, merge, release | change, merge, release | merge, release | escalation | none |

## Evidence rules

A level is credited to a component group only when all hold:

1. **Running evidence, not documentation.** A test, a log, or an unattended run history shows the behavior. A README or plan does not count.
2. **The mechanism is wired into the loop.** A component that exists standalone but is not called by the main pipeline counts as a mechanism, not as operation.
3. **The weakest hard gate caps the whole.** If every merge needs interactive human approval, the factory cannot score above L3 whatever else it has.
4. **L4 needs history.** Unattended operation requires measured success, escape and intervention rates over time. Passing tests alone is L3.
5. **L5 needs self-governance.** Sealed self-modification gates, a working halt, and deployment with automated rollback, all shown under load.
6. **Two numbers, never one.** The *operational autonomy level* is an integer: the minimum over the six mandatory stages (intent and specification, planning, generation, verification, merge, release and deployment), with the limiting stages named. The *component maturity profile* is one fractional score per group (for example 2.9 means L2 operation with L3 mechanisms partly in place), scored 1.0 to 5.0. The profile mean is a maturity statistic, not an autonomy level.
7. **Scored against a rubric.** `model/RUBRIC.md` defines evidence grades (E0 to E3) and the scoring rules. Three blind raters using different methods score independently; the consolidated value is the median, with agreement statistics (Krippendorff's alpha, spread) reported. Items where raters disagree are listed as `adjudication: pending` until a person decides; decisions are recorded in `model/adjudication.json`.

## Moving up

- L2 to L3: a spec gate, task DAG, layered verify command, and a defined approval point at each of spec, merge and release.
- L3 to L4: policy-based auto-merge with risk scoring, an escalation queue, an unattended run history, mandatory independent review and a ground-truth evaluation harness.
- L4 to L5: automated intake, deployment with canary and rollback, controlled self-improvement, and proven safety under long unattended load.

The assessed estate's concrete blockers, aimed at the limiting stages, are in `model/assessment.json` (`blockers_to_next_level`).
