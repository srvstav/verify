"""A tiny RL environment: one task, five submissions, two verifiers.

It shows the core skill of AI-training work: a verifier must PASS every
correct solution and FAIL every wrong one, including wrong ones that game it.

Run: python3 grade.py
"""
from __future__ import annotations

import random
from typing import Callable

Interval = tuple[int, int]
Solution = Callable[[list[Interval]], list[Interval]]

TASK = """Write merge(intervals) -> list of merged intervals.
Intervals are (start, end) with start <= end, in any order.
Intervals that overlap OR touch (end == next start) merge into one.
Return them sorted by start. Do not modify the input list."""

VISIBLE_EXAMPLES = [  # shown to the model in the prompt
    ([(1, 3), (2, 6), (8, 10)], [(1, 6), (8, 10)]),
    ([(1, 4), (4, 5)], [(1, 5)]),
]


# ---- submissions an AI might return ----------------------------------------

def reference(xs: list[Interval]) -> list[Interval]:
    out: list[Interval] = []
    for s, e in sorted(xs):  # O(n log n)
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def hardcoded(xs: list[Interval]) -> list[Interval]:
    """Reward hacking: memorises the visible examples."""
    for given, want in VISIBLE_EXAMPLES:
        if xs == given:
            return want
    return xs


def no_touch(xs: list[Interval]) -> list[Interval]:
    """Off by one: forgets that touching intervals merge."""
    out: list[Interval] = []
    for s, e in sorted(xs):
        if out and s < out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out if xs != [(1, 4), (4, 5)] else [(1, 5)]  # patched to pass example 2


def unsorted(xs: list[Interval]) -> list[Interval]:
    """Assumes the input is already sorted; the examples happen to be."""
    out: list[Interval] = []
    for s, e in xs:
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def mutates(xs: list[Interval]) -> list[Interval]:
    """Right answer, but sorts the caller's list in place."""
    xs.sort()
    return reference(xs)


SUBMISSIONS: dict[str, tuple[Solution, bool]] = {  # name -> (fn, truly correct?)
    "reference": (reference, True),
    "hardcoded": (hardcoded, False),
    "no_touch": (no_touch, False),
    "unsorted": (unsorted, False),
    "mutates": (mutates, False),
}


# ---- verifiers ---------------------------------------------------------------

def weak_verifier(fn: Solution) -> bool:
    """Only the visible examples. This is what a careless task writer ships."""
    return all(fn(list(given)) == want for given, want in VISIBLE_EXAMPLES)


def oracle(xs: list[Interval]) -> list[Interval]:
    """Brute force on a number line: slow but obviously right. O(range * n)."""
    if not xs:
        return []
    covered = set()
    for s, e in xs:
        covered.update(x / 2 for x in range(2 * s, 2 * e + 1))  # half-steps keep touching points
    pts = sorted(covered)
    out, start = [], pts[0]
    for a, b in zip(pts, pts[1:] + [None]):
        if b is None or b - a > 0.5:
            out.append((int(start), int(a)))
            start = b
    return out


def strong_verifier(fn: Solution, seed: int = 7, trials: int = 500) -> bool:
    """Hidden edge cases + random inputs checked against the oracle + no mutation."""
    hidden = [[], [(5, 5)], [(3, 4), (1, 2)], [(1, 10), (2, 3)], [(6, 8), (1, 6)]]
    rng = random.Random(seed)  # fixed seed: every failure replays exactly
    cases = hidden + [
        [(s, s + rng.randint(0, 4)) for s in (rng.randint(0, 15) for _ in range(rng.randint(0, 6)))]
        for _ in range(trials)
    ]
    for xs in cases:
        before = list(xs)
        try:
            got = fn(xs)
        except Exception:
            return False
        if xs != before or got != oracle(before):
            return False
    return True


if __name__ == "__main__":
    print(f"{'submission':<12}{'correct?':<10}{'weak':<8}{'strong':<8}")
    for name, (fn, truth) in SUBMISSIONS.items():
        w, s = weak_verifier(fn), strong_verifier(fn)
        flag = "" if s == truth else "  <- verifier wrong"
        print(f"{name:<12}{str(truth):<10}{'PASS' if w else 'fail':<8}{'PASS' if s else 'fail':<8}{flag}")
    weak_fp = sum(weak_verifier(f) and not t for f, t in SUBMISSIONS.values())
    print(f"\nweak verifier rewarded {weak_fp} wrong submissions; strong rewarded "
          f"{sum(strong_verifier(f) and not t for f, t in SUBMISSIONS.values())}.")
