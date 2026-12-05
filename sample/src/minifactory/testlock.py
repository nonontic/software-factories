"""Test Lock Manifest (C-TESTLOCK): SHA-256 manifest of synthesized tests."""
from __future__ import annotations

import hashlib
import json


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestLock:
    __test__ = False  # not a pytest class

    def __init__(self, hashes: dict[str, str]):
        self.hashes = dict(sorted(hashes.items()))

    @classmethod
    def lock(cls, files: dict[str, str]) -> "TestLock":
        return cls({name: sha256(body) for name, body in files.items()})

    def verify(self, files: dict[str, str]) -> list[str]:
        """Return violations: locked tests that are missing or changed."""
        bad = []
        for name, digest in self.hashes.items():
            if name not in files:
                bad.append(f"{name}: missing")
            elif sha256(files[name]) != digest:
                bad.append(f"{name}: modified after lock")
        return bad

    def to_json(self) -> str:
        return json.dumps(self.hashes, indent=2, sort_keys=True)
