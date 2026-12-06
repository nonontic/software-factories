"""Shared helpers for the generators: load components.json, derive stable names."""
import json
import os
import re
import sys

CHECK_FAILED = []

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model", "components.json")


def load():
    with open(MODEL, encoding="utf-8") as fh:
        return json.load(fh)


def pascal(name):
    """'Contract & Schema Registry' -> 'ContractSchemaRegistry'."""
    words = re.findall(r"[A-Za-z0-9]+", name)
    return "".join(w[0].upper() + w[1:] for w in words)


def camel_rel(rel):
    """'GOVERNED_BY' -> 'governedBy'."""
    parts = rel.lower().split("_")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def ttl_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def cy_str(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def write(path, text):
    full = os.path.join(ROOT, path)
    if "--check" in sys.argv:
        try:
            with open(full, encoding="utf-8", newline="") as fh:
                same = fh.read() == text
        except FileNotFoundError:
            same = False
        if not same:
            print(f"OUT OF SYNC: {path} (run the generator without --check)")
            CHECK_FAILED.append(path)
        return
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def finish():
    """Exit non-zero if --check found out-of-sync files."""
    if CHECK_FAILED:
        sys.exit(1)
