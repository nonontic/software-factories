"""Kill Switch (C-KILL): a sentinel file that halts the loop at every level."""
from __future__ import annotations

from pathlib import Path


class KillSwitch:
    def __init__(self, path: str | Path | None):
        self.path = Path(path) if path else None

    def engaged(self) -> bool:
        return bool(self.path and self.path.exists())

    def engage(self, reason: str = "halt") -> None:
        if self.path:
            self.path.write_text(reason + "\n", encoding="utf-8")

    def clear(self) -> None:
        if self.path and self.path.exists():
            self.path.unlink()
