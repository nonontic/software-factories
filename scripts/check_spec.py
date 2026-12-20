#!/usr/bin/env python3
"""Check spec/: JSON Schemas, examples, requirement IDs and the traceability matrix.

Run:  uv run --quiet --with jsonschema python scripts/check_spec.py [--fix-nature]

Checks
  1. every spec/schemas/*.schema.json is a valid JSON Schema 2020-12 document with a unique $id;
  2. every spec/schemas/examples/<name>[.<variant>].json validates against <name>.schema.json;
     every spec/schemas/examples/invalid/<name>[.<variant>].json is REJECTED by it;
  3. every component id (C-...) mentioned in an example exists in model/components.json;
  4. every requirement block in spec/*.md is well formed: unique ID, real component IDs,
     nature equal to the natures of its components, level L3/L4/L5, phase consistent with
     level, a known verification method, an RFC 2119 keyword in the statement, and sample
     references that exist (file and def/class name);
  5. every SF-XXX-NNN mentioned anywhere in spec/ is defined, and every component in the
     model is covered by at least one requirement;
  6. spec/13-traceability.md is in sync (scripts/gen_traceability.py --check).

--fix-nature rewrites each requirement's *Nature:* field from its components, then re-checks.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from specreq import (ID_RE, KEYWORDS, LEVELS, NATURES, PHASES, ROOT, SAMPLE, SPEC, VERIFY,  # noqa: E402
                     load_model, parse, spec_files, unfenced_lines)

SCHEMAS = SPEC / "schemas"
DRAFT = "https://json-schema.org/draft/2020-12/schema"


def check_schemas(errs: list[str]) -> int:
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
        from referencing.jsonschema import DRAFT202012
    except ImportError:
        errs.append("jsonschema (with referencing) is required: uv run --with jsonschema ...")
        return 0
    schemas: dict[str, dict] = {}
    ids: dict[str, str] = {}
    for p in sorted(SCHEMAS.glob("*.schema.json")):
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errs.append(f"{p.name}: invalid JSON: {e}")
            continue
        if s.get("$schema") != DRAFT:
            errs.append(f"{p.name}: $schema must be {DRAFT}")
        sid = s.get("$id", "")
        if not sid.endswith("/" + p.name):
            errs.append(f"{p.name}: $id must end with /{p.name}")
        if sid in ids:
            errs.append(f"{p.name}: duplicate $id with {ids[sid]}")
        ids[sid] = p.name
        try:
            Draft202012Validator.check_schema(s)
        except Exception as e:  # SchemaError
            errs.append(f"{p.name}: not a valid 2020-12 schema: {str(e).splitlines()[0]}")
            continue
        schemas[p.name[: -len(".schema.json")]] = s
    if not schemas:
        errs.append("no schemas found in spec/schemas")
        return 0
    registry = Registry().with_resources(
        (s["$id"], Resource.from_contents(s, default_specification=DRAFT202012)) for s in schemas.values())

    known = {c["id"] for c in load_model()["components"]}
    n = 0
    covered: set[str] = set()

    def validator(name: str):
        return Draft202012Validator(schemas[name], registry=registry)

    def target(p: Path) -> str | None:
        base = p.name.split(".")[0]
        if base not in schemas:
            errs.append(f"examples/{p.relative_to(SCHEMAS / 'examples')}: no schema named {base}.schema.json")
            return None
        return base

    for p in sorted((SCHEMAS / "examples").glob("*.json")):
        name = target(p)
        if not name:
            continue
        inst = json.loads(p.read_text(encoding="utf-8"))
        problems = sorted(validator(name).iter_errors(inst), key=lambda e: list(e.path))
        for e in problems[:5]:
            errs.append(f"examples/{p.name}: {'/'.join(map(str, e.path)) or '<root>'}: {e.message[:160]}")
        for cid in set(re.findall(r"\bC-[A-Z]+\b", p.read_text(encoding="utf-8"))):
            if cid not in known:
                errs.append(f"examples/{p.name}: unknown component id {cid}")
        covered.add(name)
        n += 1
    for p in sorted((SCHEMAS / "examples" / "invalid").glob("*.json")):
        name = target(p)
        if not name:
            continue
        inst = json.loads(p.read_text(encoding="utf-8"))
        if validator(name).is_valid(inst):
            errs.append(f"examples/invalid/{p.name}: should be rejected by {name}.schema.json but validates")
        n += 1
    for name in schemas:
        if name != "common" and name not in covered:
            errs.append(f"{name}.schema.json has no valid example in spec/schemas/examples/")
    print(f"   schemas: {len(schemas)}; examples checked: {n}")
    return len(schemas)


def sample_ref_ok(ref: str) -> str | None:
    path, _, sym = ref.partition("::")
    p = SAMPLE / path
    if not p.is_file():
        return f"sample file {path} not found under sample/"
    if sym:
        name = sym.split(".")[-1]
        if not re.search(rf"^\s*(def|class)\s+{re.escape(name)}\b", p.read_text(encoding="utf-8"), re.M):
            return f"{name} not defined in sample/{path}"
    return None


def fix_nature(natures_of: dict[str, str]) -> None:
    from specreq import META_RE
    for path in spec_files():
        text = path.read_text(encoding="utf-8")
        out = []
        for line in text.splitlines(keepends=True):
            m = META_RE.match(line.strip()) if line.startswith("*Components:*") else None
            if m:
                comps = [c.strip().strip("`") for c in re.split(r"[;,]", m.group("comp")) if c.strip()]
                nat = ", ".join(sorted({natures_of.get(c, "?") for c in comps}))
                line = re.sub(r"(\*Nature:\*\s*)[^·]+?(\s*·)", lambda mm, nat=nat: mm.group(1) + nat + mm.group(2), line, count=1)
            out.append(line)
        new = "".join(out)
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"   fixed nature in {path.name}")


def check_requirements(errs: list[str]) -> list:
    model = load_model()
    natures_of = {c["id"]: c["nature"] for c in model["components"]}
    reqs = parse()
    seen: dict[str, str] = {}
    used: set[str] = set()
    for r in reqs:
        where = f"{r.file}:{r.line} {r.id}"
        if r.id in seen:
            errs.append(f"{where}: duplicate id (also {seen[r.id]})")
        seen[r.id] = f"{r.file}:{r.line}"
        if not r.meta_ok:
            errs.append(f"{where}: missing or malformed metadata line")
            continue
        if not r.components:
            errs.append(f"{where}: no components")
        for c in r.components:
            if c not in natures_of:
                errs.append(f"{where}: unknown component {c}")
            used.add(c)
        want = sorted({natures_of.get(c, "?") for c in r.components})
        if sorted(r.nature) != want:
            errs.append(f"{where}: nature {r.nature} should be {want} (run with --fix-nature)")
        for n_ in r.nature:
            if n_ not in NATURES:
                errs.append(f"{where}: unknown nature {n_}")
        if r.level not in LEVELS:
            errs.append(f"{where}: level {r.level!r} not in {LEVELS}")
        if PHASES.get(r.phase) != r.level:
            errs.append(f"{where}: phase {r.phase!r} inconsistent with level {r.level} "
                        f"(P0/P1->L3, P2/P3->L4, P4/P5->L5)")
        if r.verify not in VERIFY:
            errs.append(f"{where}: verification {r.verify!r} not in {VERIFY}")
        if not KEYWORDS.search(r.statement):
            errs.append(f"{where}: statement has no RFC 2119 keyword")
        for ref in r.sample:
            bad = sample_ref_ok(ref)
            if bad:
                errs.append(f"{where}: {bad}")
    for c in natures_of:
        if c not in used:
            errs.append(f"component {c} is not covered by any requirement")
    defined = set(seen)
    for p in sorted(SPEC.glob("*.md")):
        for i, line in unfenced_lines(p):
            for ref in ID_RE.findall(line):
                if ref not in defined:
                    errs.append(f"{p.name}:{i}: reference to undefined requirement {ref}")
    by_level = {lv: sum(1 for r in reqs if r.level == lv) for lv in LEVELS}
    print(f"   requirements: {len(reqs)} ({', '.join(f'{k}: {v}' for k, v in by_level.items())}); "
          f"components covered: {len(used & set(natures_of))}/{len(natures_of)}")
    return reqs


def main() -> int:
    if "--fix-nature" in sys.argv:
        fix_nature({c["id"]: c["nature"] for c in load_model()["components"]})
    errs: list[str] = []
    check_schemas(errs)
    check_requirements(errs)
    gen = subprocess.run([sys.executable, str(ROOT / "scripts/gen_traceability.py"), "--check"],
                         capture_output=True, text=True)
    if gen.returncode != 0:
        errs.append("traceability matrix out of sync: " + (gen.stdout + gen.stderr).strip().splitlines()[-1])
    for e in errs:
        print("   ERROR " + e)
    print(f"   check_spec: {'OK' if not errs else f'{len(errs)} error(s)'}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
