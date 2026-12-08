#!/usr/bin/env python3
"""
Experiment 21 -- the width at which the assay stops carrying signal.

Experiments 17 to 20 chased the wall at large candidate counts as a
computational problem: the posterior's memory, the decoder, the particle
cloud's mixing. All three are real and none of them is the cause.

This computes, in closed form from the oracle's own calibration constants, the
expected colony count of the BEST POSSIBLE pool at each candidate count. No
simulation, no seeds, nothing to tune.

For a pool of size s drawn from n candidates with a hidden recipe of K = 4:

    P(exactly 3 of 4 in pool) = C(4,3)·C(n-4, s-3) / C(n, s)
    P(all 4 in pool)          =        C(n-4, s-4) / C(n, s)
    E[colonies]               = BASE · (P3·PARTIAL_3 + P4) · exp(-DECAY·(s-4))

Two forces close on the pool from both sides and leave nothing in between:
the size penalty kills large pools, and the all-or-nothing threshold means
small pools essentially never contain three of the four. Maximising over s
therefore gives the best any pooling scheme can do at that width.

What it shows: the 2006-calibrated assay supports search to about 120
candidates. At 1600 the best pool yields 1.6e-4 colonies, so roughly 6,400
experiments buy a single colony against a budget of 150. The measured accuracy
decay in experiment 19 -- 10/10 at 120, 7/10 at 250, 4/9 at 500, 0/8 at 1000 --
tracks this curve exactly.

The consequence for the framing question is stronger than the one we set out
to measure: Yamanaka's literature filter down to 24 candidates was not a
shortcut the method could have skipped. It was a physical precondition.

The same calculation under a graded fall-off -- efficiency rho^(factors
missing), with rho = 0.77 as measured on Norman et al. in experiment 13 --
is printed beside it, because there the signal does not die with width.

Writes results/21_signal_limit.csv.
"""

from __future__ import annotations

import csv
import pathlib
from math import comb, exp

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

BASE, DECAY, PARTIAL_3, K = 45.0, 0.0357, 0.10, 4
MEASURED_RHO = 0.77
WIDTHS = (24, 32, 40, 48, 60, 80, 100, 120, 160, 250, 500, 1000, 1600)


def gap_rate(n: int, s: int) -> float:
    """Expected colonies, 2006 calibration: rho one short, zero below."""
    if s < 3 or s > n:
        return 0.0
    p3 = comb(K, 3) * comb(n - K, s - 3) / comb(n, s)
    p4 = comb(n - K, s - 4) / comb(n, s) if s >= 4 else 0.0
    return BASE * (p3 * PARTIAL_3 + p4) * exp(-DECAY * max(0, s - K))


def graded_rate(n: int, s: int, rho: float = MEASURED_RHO) -> float:
    """Expected colonies with efficiency rho^(factors missing)."""
    if s < 1 or s > n:
        return 0.0
    ev = 0.0
    for h in range(K + 1):
        if s - h < 0 or n - K < s - h:
            continue
        ev += comb(K, h) * comb(n - K, s - h) / comb(n, s) * rho ** (K - h)
    return BASE * ev * exp(-DECAY * max(0, s - K))


def best_pool(n, rate):
    best_s, best_v = 0, 0.0
    for s in range(1, min(n, 400) + 1):
        v = rate(n, s)
        if v > best_v:
            best_v, best_s = v, s
    return best_s, best_v


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    rows = []
    print("\n  Experiment 21 -- signal at the best possible pool, closed form")
    print(f"  {'n':>6}{'gap: size':>11}{'gap: E[col]':>14}{'pools/colony':>14}"
          f"{'graded: size':>14}{'graded: E[col]':>16}")
    for n in WIDTHS:
        gs, gv = best_pool(n, gap_rate)
        rs, rv = best_pool(n, graded_rate)
        need = (1.0 / gv) if gv > 0 else float("inf")
        print(f"  {n:>6}{gs:>11}{gv:>14.3e}"
              f"{(f'{need:,.0f}' if need < 1e12 else 'unreachable'):>14}"
              f"{rs:>14}{rv:>16.2f}")
        rows.append({"n_candidates": n, "gap_best_pool_size": gs,
                     "gap_expected_colonies": f"{gv:.6e}",
                     "gap_pools_per_colony": (round(need) if need < 1e12 else ""),
                     "graded_best_pool_size": rs,
                     "graded_expected_colonies": round(rv, 4)})
    with (RESULTS / "21_signal_limit.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"\n  written {RESULTS / '21_signal_limit.csv'}\n")


if __name__ == "__main__":
    main()
