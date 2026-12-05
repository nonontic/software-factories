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

## Test

    pip install pytest && pytest -q

The sandbox is a teaching sandbox (isolated interpreter, scrubbed env, timeout, rlimits),
not a security boundary.
