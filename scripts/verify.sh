#!/usr/bin/env bash
# One command that checks everything in this repository.
# Usage: scripts/verify.sh [--only model|ontology|graph|sample|spec|diagrams]
# Set VERIFY_REQUIRE_DIAGRAMS=1 (CI does) to fail instead of skipping when diagrams-as-code is missing.
set -euo pipefail
cd "$(dirname "$0")/.."
ONLY="${2:-}"; [[ "${1:-}" == "--only" ]] || ONLY=""
run() { [[ -z "$ONLY" || "$ONLY" == "$1" ]]; }
pass=0; fail=0
step() { local name="$1"; shift; echo "== $name"; if "$@"; then echo "   PASS $name"; pass=$((pass+1)); else echo "   FAIL $name"; fail=$((fail+1)); fi; }

if run model; then
  step "model integrity" python3 scripts/check_model.py
  step "assessment consolidated from raters" python3 scripts/consolidate_assessment.py --check
  step "quoted counts match model/facts.json" uv run --quiet --no-project --with rdflib --with pytest python scripts/check_facts.py --check
fi
if run graph; then
  step "cypher in sync with model" bash -c 'python3 scripts/gen_cypher.py --check'
  step "instances in sync with model" bash -c 'python3 scripts/gen_instances.py --check'
fi
if run ontology; then
  step "ontology parse + reasoning path + SHACL" uv run --quiet --with rdflib --with pyshacl python scripts/validate_ontology.py
  step "ontology competency questions" uv run --quiet --with rdflib --with pyshacl python scripts/competency.py
fi
if run sample; then
  step "sample tests" bash -c 'cd sample && PYTHONPATH=src uv run --quiet --no-project --with pytest python -m pytest -q'
fi
if run spec; then
  step "spec schemas and traceability" uv run --quiet --with jsonschema python scripts/check_spec.py
fi
if run diagrams; then
  if python3 -c 'import diagrams_as_code' 2>/dev/null; then
    step "diagrams render" python3 diagrams/render_all.py
  else
    if [[ "${VERIFY_REQUIRE_DIAGRAMS:-}" == 1 ]]; then
      echo "== diagrams render: FAIL (diagrams_as_code not importable)"; fail=$((fail+1))
    else
      echo "== diagrams render: SKIP (pip install git+https://github.com/bsommers/diagrams-as-code)"
    fi
  fi
fi
echo "verify: $pass passed, $fail failed"
[[ $fail -eq 0 ]]
