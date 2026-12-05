"""Budget Governor (C-BUDGET): attempts, wall-clock time and token limits."""
from __future__ import annotations

import time
from typing import Callable


class Budget:
    def __init__(self, max_attempts: int = 5, max_seconds: float = 120.0, max_tokens: int = 100_000,
                 clock: Callable[[], float] = time.monotonic):
        self.max_attempts, self.max_seconds, self.max_tokens = max_attempts, max_seconds, max_tokens
        self.clock = clock
        self.started = clock()
        self.attempts = 0
        self.tokens = 0

    def start_attempt(self) -> int:
        self.attempts += 1
        return self.attempts

    def charge_tokens(self, n: int) -> None:
        self.tokens += n

    def exhausted(self) -> str | None:
        """Name of the exhausted resource, or None."""
        if self.attempts >= self.max_attempts:
            return "attempts"
        if self.tokens >= self.max_tokens:
            return "tokens"
        if self.clock() - self.started >= self.max_seconds:
            return "time"
        return None

    def extend(self, attempts: int = 2, tokens: int = 10_000, seconds: float = 60.0) -> None:
        """Grant more budget (what a human does when handling an escalation)."""
        self.max_attempts += attempts
        self.max_tokens += tokens
        self.max_seconds += seconds
