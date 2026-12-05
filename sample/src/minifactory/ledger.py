"""Run ledger (C-TELEMETRY): append-only JSONL, deterministic given an injected clock."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Callable


class Ledger:
    def __init__(self, path: str | Path | None = None, clock: Callable[[], float] = time.time):
        self.path = Path(path) if path else None
        self.clock = clock
        self.entries: list[dict] = []

    def record(self, event: str, **fields) -> dict:
        entry = {"seq": len(self.entries) + 1, "ts": self.clock(), "event": event, **fields}
        self.entries.append(entry)
        if self.path:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(self.dumps(entry) + "\n")
        return entry

    @staticmethod
    def dumps(entry: dict) -> str:
        return json.dumps(entry, sort_keys=True, separators=(",", ":"))

    def text(self) -> str:
        return "".join(self.dumps(e) + "\n" for e in self.entries)
