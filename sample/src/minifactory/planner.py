"""Planner (C-PLANNER): a task DAG with deterministic topological order."""
from __future__ import annotations

import heapq
from dataclasses import dataclass


class CycleError(ValueError):
    """Raised when the task graph contains a dependency cycle."""


@dataclass(frozen=True)
class Task:
    id: str
    deps: tuple[str, ...] = ()
    description: str = ""


class Plan:
    def __init__(self, tasks: list[Task]):
        self.tasks = {t.id: t for t in tasks}
        if len(self.tasks) != len(tasks):
            raise ValueError("duplicate task id")
        for t in tasks:
            for d in t.deps:
                if d not in self.tasks:
                    raise ValueError(f"task {t.id!r} depends on unknown task {d!r}")
        self._order = self._toposort()

    def _toposort(self) -> list[str]:
        """Kahn's algorithm; ties broken alphabetically for determinism."""
        indeg = {i: len(t.deps) for i, t in self.tasks.items()}
        children: dict[str, list[str]] = {i: [] for i in self.tasks}
        for t in self.tasks.values():
            for d in t.deps:
                children[d].append(t.id)
        ready = [i for i, n in indeg.items() if n == 0]
        heapq.heapify(ready)
        out: list[str] = []
        while ready:
            cur = heapq.heappop(ready)
            out.append(cur)
            for ch in children[cur]:
                indeg[ch] -= 1
                if indeg[ch] == 0:
                    heapq.heappush(ready, ch)
        if len(out) != len(self.tasks):
            stuck = sorted(set(self.tasks) - set(out))
            raise CycleError(f"dependency cycle among: {', '.join(stuck)}")
        return out

    def order(self) -> list[str]:
        return list(self._order)


def plan_for_spec(spec) -> Plan:
    """The fixed spec-to-ship pipeline, with one generate task per function."""
    gens = [Task(f"generate:{f}", ("lock_tests",), f"implement {f}") for f in spec.functions()]
    gen_ids = tuple(g.id for g in gens)
    return Plan(
        [
            Task("synthesize_tests", (), "turn criteria into unittest files"),
            Task("lock_tests", ("synthesize_tests",), "hash tests into a manifest"),
            *gens,
            Task("verify", gen_ids, "run layered gates"),
            Task("package", ("verify",), "write release directory"),
        ]
    )
