# Contributing

Thanks for helping. The short version:

1. **Edit the model, not the outputs.** `model/components.json` is the source of truth. Files marked `GENERATED` (Cypher, GraphML, ontology tiers 3-4, shapes, instances) are rebuilt by `scripts/gen_*.py`. See `docs/HOWTO.md`.
2. **Never rename IDs.** Add new `C-*`, `G-*` ids instead.
3. **Run `scripts/verify.sh` before opening a pull request.** It must end with `0 failed`.
4. **Keep it anonymous.** No names of private repositories, projects, hosts, people, usernames or local paths in any file (public dependency URLs and the license holder are the exceptions). Use generic component names.
5. **Claims need evidence.** A change to the assessment must cite running evidence in generic terms (see `docs/LEVELS.md`), not documentation.
6. **Keep numbers in sync.** If counts change (components, relationships, triples, nodes, tests, requirements), run `uv run --no-project --with rdflib --with pytest python scripts/check_facts.py` to refresh `model/facts.json`, then fix every doc line it reports. `verify.sh` fails while any quoted count disagrees.
7. **Sample code stays stdlib-only** and testable offline; add a test with each behavior change.

By contributing you agree your work is licensed under Apache-2.0.
