"""Kill-switch control plane (C-KILL): halting must *revoke*, not just ask.

Independently enforceable actions, each recorded to the ledger:
terminate (stop running work), revoke_credentials (invalidate issued tokens),
freeze_merges, freeze_deploys, rollback (undo a release via an injected handler).
`halt()` performs all of the stopping actions and engages the sentinel file.
Everything here is a local, fake-able simulation; real systems need real revokers.
"""
from __future__ import annotations

from typing import Callable

from .killswitch import KillSwitch
from .ledger import Ledger


class Halted(RuntimeError):
    """Raised when an action is attempted while its control is frozen."""


class CredentialStore:
    """Fake credential issuer: deterministic tokens, revocable."""

    def __init__(self) -> None:
        self._tokens: dict[str, str] = {}  # token -> owner
        self._revoked: set[str] = set()
        self._n = 0

    def issue(self, owner: str) -> str:
        self._n += 1
        token = f"fake-token-{self._n:04d}"
        self._tokens[token] = owner
        return token

    def is_valid(self, token: str) -> bool:
        return token in self._tokens and token not in self._revoked

    def revoke_all(self) -> list[str]:
        newly = sorted(t for t in self._tokens if t not in self._revoked)
        self._revoked.update(newly)
        return newly


class ControlPlane:
    def __init__(self, ledger: Ledger, credentials: CredentialStore | None = None,
                 killswitch: KillSwitch | None = None):
        self.ledger = ledger
        self.credentials = credentials or CredentialStore()
        self.killswitch = killswitch or KillSwitch(None)
        self.merges_frozen = False
        self.deploys_frozen = False
        self.terminated = False
        self.rollback_handler: Callable[[str], None] | None = None
        self._terminators: list[Callable[[], None]] = []

    @property
    def halted(self) -> bool:
        return self.terminated or (self.merges_frozen and self.deploys_frozen)

    def register_terminator(self, fn: Callable[[], None]) -> None:
        self._terminators.append(fn)

    def _log(self, action: str, reason: str, **extra) -> None:
        self.ledger.record("controlplane", action=action, reason=reason, **extra)

    def terminate(self, reason: str = "") -> None:
        for fn in self._terminators:
            fn()
        self.terminated = True
        self._log("terminate", reason, terminators=len(self._terminators))

    def revoke_credentials(self, reason: str = "") -> list[str]:
        revoked = self.credentials.revoke_all()
        self._log("revoke_credentials", reason, revoked=revoked)
        return revoked

    def freeze_merges(self, reason: str = "") -> None:
        self.merges_frozen = True
        self._log("freeze_merges", reason)

    def freeze_deploys(self, reason: str = "") -> None:
        self.deploys_frozen = True
        self._log("freeze_deploys", reason)

    def rollback(self, target: str, reason: str = "") -> bool:
        done = False
        if self.rollback_handler is not None:
            self.rollback_handler(target)
            done = True
        self._log("rollback", reason, target=target, performed=done)
        return done

    def halt(self, reason: str = "halt") -> None:
        """Sticky full stop: terminate, revoke, freeze both, engage the sentinel."""
        self.terminate(reason)
        self.revoke_credentials(reason)
        self.freeze_merges(reason)
        self.freeze_deploys(reason)
        self.killswitch.engage(reason)

    def check_merge(self) -> None:
        if self.merges_frozen:
            raise Halted("merges are frozen")

    def check_deploy(self) -> None:
        if self.deploys_frozen:
            raise Halted("deploys are frozen")
