"""Shared parser for requirement blocks in spec/*.md (stdlib only).

A requirement block looks like this (see spec/README.md, "How to read"):

    #### SF-VER-012 Kill-before-lock

    *Components:* C-TESTSYN, C-TESTLOCK · *Nature:* artifact, module · *Level:* L4 · *Phase:* P2 · *Verify:* test · *Sample:* tests/test_x.py::test_y

    The Test Synthesizer MUST ...

The statement is the text after the metadata line up to the next heading.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"
SAMPLE = ROOT / "sample"

ID_RE = re.compile(r"\bSF-[A-Z]{3}-\d{3}\b")
HEAD_RE = re.compile(r"^#{2,6}\s+(SF-[A-Z]{3}-\d{3})\s+(.+?)\s*$")
META_RE = re.compile(
    r"^\*Components:\*\s*(?P<comp>[^·]+?)\s*·\s*\*Nature:\*\s*(?P<nature>[^·]+?)\s*·\s*"
    r"\*Level:\*\s*(?P<level>[^·]+?)\s*·\s*\*Phase:\*\s*(?P<phase>[^·]+?)\s*·\s*"
    r"\*Verify:\*\s*(?P<verify>[^·]+?)\s*(?:·\s*\*Sample:\*\s*(?P<sample>.+?))?\s*$")

LEVELS = ("L3", "L4", "L5")
PHASES = {"P0": "L3", "P1": "L3", "P2": "L4", "P3": "L4", "P4": "L5", "P5": "L5"}
VERIFY = ("test", "analysis", "inspection", "demonstration-run")
NATURES = ("service", "module", "artifact", "policy", "role")
KEYWORDS = re.compile(r"\b(MUST|SHOULD|MAY|SHALL|REQUIRED|RECOMMENDED|OPTIONAL)\b")


@dataclass
class Requirement:
    id: str
    title: str
    file: str
    line: int
    components: list[str] = field(default_factory=list)
    nature: list[str] = field(default_factory=list)
    level: str = ""
    phase: str = ""
    verify: str = ""
    sample: list[str] = field(default_factory=list)
    statement: str = ""
    meta_ok: bool = False


def split(s: str | None) -> list[str]:
    return [x.strip().strip("`") for x in re.split(r"[;,]", s or "") if x.strip()]


def spec_files() -> list[Path]:
    return sorted(p for p in SPEC.glob("*.md") if p.name != "13-traceability.md")


def parse(paths: list[Path] | None = None) -> list[Requirement]:
    reqs: list[Requirement] = []
    for path in paths or spec_files():
        lines = path.read_text(encoding="utf-8").splitlines()
        cur: Requirement | None = None
        body: list[str] = []

        def close() -> None:  # called inside the loop below, so late binding is intended
            if cur is not None:  # noqa: B023
                cur.statement = " ".join(x.strip() for x in body if x.strip())  # noqa: B023

        fence = False
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            m = HEAD_RE.match(line)
            if m:
                close()
                cur = Requirement(m.group(1), m.group(2), path.name, i)
                reqs.append(cur)
                body = []
                continue
            if line.startswith("#"):
                close()
                cur = None
                body = []
                continue
            if cur is None:
                continue
            if not cur.meta_ok and line.startswith("*Components:*"):
                mm = META_RE.match(line.strip())
                if mm:
                    cur.components = split(mm.group("comp"))
                    cur.nature = split(mm.group("nature"))
                    cur.level = mm.group("level").strip()
                    cur.phase = mm.group("phase").strip()
                    cur.verify = mm.group("verify").strip()
                    cur.sample = split(mm.group("sample"))
                    cur.meta_ok = True
                continue
            body.append(line)
        close()
    return reqs


def unfenced_lines(path: Path):
    """(line number, text) for lines outside fenced code blocks."""
    fence = False
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            yield i, line


def load_model() -> dict:
    return json.loads((ROOT / "model/components.json").read_text(encoding="utf-8"))
