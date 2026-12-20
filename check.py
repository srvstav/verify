"""Day 1: a tiny model checker. It tries every possible ordering of two
concurrent bank transfers and proves (or breaks) an invariant.

Run: python3 check.py
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, replace
from typing import Callable, Iterator

AMOUNT = 60
START = (100, 0)  # balances of A and B


@dataclass(frozen=True)
class State:
    a: int
    b: int
    pcs: tuple[int, ...]      # program counter of each process
    seen: tuple[int, ...]     # the balance each process read
    lock: int | None = None   # which process holds the lock, if any


def step_unsafe(s: State, p: int) -> State | None:
    """Read, check, debit, credit: four separate steps, no lock."""
    pc = s.pcs[p]
    pcs, seen = list(s.pcs), list(s.seen)
    match pc:
        case 0:  # read A
            seen[p] = s.a; pcs[p] = 1
            return replace(s, pcs=tuple(pcs), seen=tuple(seen))
        case 1:  # check
            pcs[p] = 2 if s.seen[p] >= AMOUNT else 4
            return replace(s, pcs=tuple(pcs))
        case 2:  # debit, using the value read earlier
            pcs[p] = 3
            return replace(s, a=s.seen[p] - AMOUNT, pcs=tuple(pcs))
        case 3:  # credit
            pcs[p] = 4
            return replace(s, b=s.b + AMOUNT, pcs=tuple(pcs))
    return None  # pc 4: finished


def step_locked(s: State, p: int) -> State | None:
    """Same steps, but a process must take the lock first and give it back last."""
    pc = s.pcs[p]
    if pc == 0:
        if s.lock is not None:
            return None  # blocked
        pcs = list(s.pcs); pcs[p] = 10
        return replace(s, lock=p, pcs=tuple(pcs))
    if pc == 10:  # lock held: run the unsafe body from its start
        inner = step_unsafe(replace(s, pcs=_set(s.pcs, p, 0)), p)
        return inner and replace(inner, pcs=_set(inner.pcs, p, 11))
    if pc in (11, 12, 13):  # check, debit, credit under the lock
        inner = step_unsafe(replace(s, pcs=_set(s.pcs, p, pc - 10)), p)
        nxt = inner.pcs[p] + 10
        return replace(inner, pcs=_set(inner.pcs, p, nxt))
    if pc == 14:  # release
        return replace(s, lock=None, pcs=_set(s.pcs, p, 99))
    return None


def _set(t: tuple[int, ...], i: int, v: int) -> tuple[int, ...]:
    return t[:i] + (v,) + t[i + 1:]


def in_flight(s: State) -> int:
    """Money debited from A but not yet credited to B. Forgetting this was
    the first bug in this very file: the invariant must count every place
    money can be, not only the places you print."""
    return AMOUNT * sum(pc in (3, 13) for pc in s.pcs)


def invariant(s: State) -> str | None:
    total = s.a + s.b + in_flight(s)
    if total != sum(START):
        return f"money changed: A+B+in-flight = {total}, should be {sum(START)}"
    if s.a < 0:
        return f"A went negative: {s.a}"
    return None


def explore(step: Callable[[State, int], State | None], n: int = 2) -> None:
    """Breadth-first search over every reachable state. O(states x processes)."""
    init = State(*START, pcs=(0,) * n, seen=(0,) * n)
    parent: dict[State, tuple[State, int] | None] = {init: None}
    queue = deque([init])
    while queue:
        s = queue.popleft()
        if (bad := invariant(s)):
            print(f"  BROKEN after {len(trace(parent, s))} steps: {bad}")
            for i, (who, st) in enumerate(trace(parent, s), 1):
                print(f"   {i:2}. process {who} -> A={st.a:4} B={st.b:4}")
            return
        for p in range(n):
            if (t := step(s, p)) is not None and t not in parent:
                parent[t] = (s, p)
                queue.append(t)
    print(f"  HOLDS in all {len(parent)} reachable states")


ACTIONS = {0: "read A", 1: "check balance", 2: "debit A", 3: "credit B",
           10: "read A", 11: "check balance", 12: "debit A", 13: "credit B",
           14: "release lock"}


def trace(parent: dict, s: State) -> list[tuple[str, State]]:
    out: list[tuple[str, State]] = []
    while parent[s] is not None:
        prev, p = parent[s]
        out.append((f"{p}: {ACTIONS.get(prev.pcs[p], 'take lock'):<13}", s)); s = prev
    return out[::-1]


if __name__ == "__main__":
    print("Two transfers of 60 from A=100, no lock:")
    explore(step_unsafe)
    print("\nSame transfers, with a lock:")
    explore(step_locked)
