# minifactory

A small, stdlib-only reference implementation of a spec-to-ship software factory loop,
accompanying the software factories white paper. Component IDs (C-*) in module docstrings
refer to `model/components.json`.

| Module | Component |
|---|---|
| `spec.py` | C-SPECGATE |
| `planner.py` | C-PLANNER |
| `testsynth.py`, `testlock.py` | C-TESTSYN, C-TESTLOCK |
| `generators.py` | C-LLM, C-AGENT |
| `sandbox.py` | C-SANDBOX |
| `gates.py` | C-GATES, C-STATIC |
| `budget.py`, `killswitch.py` | C-BUDGET, C-KILL |
| `controlplane.py` | C-KILL as a control plane: terminate, revoke credentials, freeze merges/deploys, rollback (GUIDANCE 2.10) |
| `risk.py` | merge policy: six-dimension risk vector, hard prohibitions first (GUIDANCE 2.9) |
| `falsepass.py` | seeded-defect harness: per-category false-pass rates with Wilson intervals (GUIDANCE 2.8) |
| `ledger.py` | C-TELEMETRY |
| `release.py` | C-PACKAGER |
| `factory.py` | the repair loop and autonomy levels L1-L5 |

## Run

    cd sample
    PYTHONPATH=src python -m minifactory levels
    PYTHONPATH=src python -m minifactory run examples/fizzbuzz.json --level L4 --out build/ --buggy-attempts 1
    PYTHONPATH=src python -m minifactory run examples/slugify.json --level L2 --approve --out build/

Autonomy: L1/L2 ask a human about every change, merge and release; L3 at merge and release;
L4 only on escalation (budget exhausted or the same gate failing repeatedly); L5 never.
The kill switch (`--kill-file PATH`) is honoured at every level.

Set `ANTHROPIC_API_KEY` and pass `--generator anthropic` to use a real model (default
`claude-sonnet-5-5`). Tests never need it.

## Assurance extras

    PYTHONPATH=src python -m minifactory falsepass

Prints per-category false-pass rates for a small demo corpus of fizzbuzz mutants, with Wilson
95% intervals and the rule of three when nothing slipped through. Categories with no mutants
(concurrency and architectural here) are shown as "not measured", never 0%. Promotion checks
(`Report.meets`) compare the upper bound, not the point estimate. The demo corpus is tiny, so
its intervals are wide on purpose.

- Oracle provenance: each synthesized test records the acceptance-criterion id it derives
  from; the `provenance` gate fails if a criterion has no test or a test has no criterion.
- Spec clarity (ambiguity) and spec validity (e.g. contradictory criteria) are separate
  results (`SpecGate.assess`), both recorded in the ledger.
- `MergePolicy` escalates on hard prohibitions (auth, crypto, secrets, policy paths, gate and
  test-lock code, constitution files) before looking at any score, then checks each risk
  dimension against its own threshold; dimensions are never summed or averaged.
- `ControlPlane.halt()` terminates, revokes (fake) credentials, freezes merges and deploys and
  engages the sentinel; every action is a ledger entry and the factory refuses to merge or
  release afterwards.

## Test

    pip install pytest && pytest -q

The sandbox is a teaching mechanism only (isolated interpreter, scrubbed env, timeout, rlimits),
not a security boundary: do not run untrusted code in it.
