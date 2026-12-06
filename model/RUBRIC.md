# Assessment rubric

This rubric is how `model/assessment.json` is scored. It is written so that a different rater, human or agent, can score the same subject and compare. It produces two separate results, and they must not be merged into one number:

1. **Operational autonomy level:** an integer from 1 to 5, the minimum over mandatory stages.
2. **Component maturity profile:** one fractional score per component group.

## Evidence grades

Every score cites evidence items. Each item has a grade.

| Grade | Meaning | Example |
|---|---|---|
| E0 | Claimed only: documentation, a README or a plan says it exists | "The factory routes tasks by cost" in an architecture document |
| E1 | Built and tested: the code exists and its own tests pass | A router module with a passing unit suite |
| E2 | Exercised: used at least once in a real run on real work, with a record | A run log showing the router chose a model for a real task |
| E3 | Operated: used repeatedly in operation, with records enough to estimate rates | Ledger entries over weeks, from which intervention and escape rates can be computed |

E0 never counts toward a score. A score's **evidence confidence** is set by the evidence beneath it:
- **low:** best support is E1;
- **medium:** best support is E2;
- **high:** best support is E3.

## Stage autonomy (integer)

The mandatory stages are:
- intent and specification;
- planning;
- generation;
- verification;
- merge;
- release and deployment.

Learning and evolution is assessed but is not mandatory for Levels 1 to 4.

A stage is at level *k* when two conditions hold:
- its normal operation matches column *k* of Table 1 in the paper (the human role per stage and level);
- the evidence rule for level *k* (paper §3.2) is met with evidence of grade **E2 or better**.

When the evidence is mixed, take the lower level. A capability that exists but is not wired into the normal path does not raise the stage.

**Operational autonomy level = min over mandatory stages.** Name the limiting stage or stages.

## Group maturity (fractional)

For each of the nine groups:

- *k* = the highest level whose description (paper §3.1 and §3.4, applied to the group's components) is fully met with **E2 or better** evidence.
- *f* = the fraction of the level *k+1* capabilities for that group that exist with **E1 or better** evidence. Round it to one decimal place and cap it at 0.9.
- Score = *k* + *f*.

A group can therefore score 2.6 when it reliably operates at Level 2 and has built, but not yet exercised, most of what Level 3 needs. The fraction rewards building; the integer requires operating.

The **profile mean** may be reported as a maturity statistic. It is never an autonomy level.

## Raters and agreement

- Use at least three raters, blind to each other's scores.
- Prefer different methods, for example: one rater reads survey notes, one inspects code, one inspects run records and history.
- Report:
  - for stages: the share of stages where all raters gave the same level, and the largest spread;
  - for groups: the mean absolute pairwise difference and Krippendorff's alpha (interval metric).
- Any group where raters differ by more than 1.0, or any stage where they disagree, goes to a human for adjudication. Record it as `adjudication: pending` until a person decides; never mark it resolved by default. Record each decision in `model/adjudication.json` with who made it and whether that person is independent of the subject.
- The consolidated score per item is the median of the raters.

## Rater output format

Each rater writes one JSON file:

```json
{
  "rater": "R1",
  "method": "survey-notes | code-inspection | run-records",
  "stages": [{"stage": "verification", "level": 3, "evidence": [{"claim": "generic description", "grade": "E2"}], "notes": ""}],
  "groups": [{"group": "G-VER", "k": 3, "f": 0.1, "score": 3.1, "evidence": [{"claim": "...", "grade": "E2"}], "next_level_built": ["..."], "next_level_missing": ["..."]}]
}
```

Evidence claims use generic component language from `model/components.json`. They never use repository names, hostnames, usernames or paths.
