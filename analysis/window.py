#!/usr/bin/env python3
"""
Aggregate experiment 18 -- the latent-size window.

Three questions, one table each: what the published window costs in correctness
when the truth lies outside it, what widening the support costs in experiments
when the truth lies inside it, and whether the edge-mass guard separates the two
without being told which is which.
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stats as S

GUARD = 0.90   # posterior mass on the largest supported size that trips it


def main(filename: str = "18_size_window.csv") -> None:
    col = S.load(filename)
    arms = ["narrow", "wide", "wide_geom"]
    arms = [a for a in arms if (col["arm"] == a).any()]
    sizes = sorted(set(int(v) for v in col["true_size"]))

    print(f"\n  Experiment 18 -- {filename}\n")

    print("  Recovery rate by true recipe size (Wilson 95%)\n")
    print(f"  {'true k':>7} " + " ".join(f"{a:>22}" for a in arms))
    for k in sizes:
        cells = []
        for a in arms:
            m = S.where(col, arm=a, true_size=k)
            ok = col["correct"][m].astype(int)
            lo, hi = S.wilson_ci(int(ok.sum()), len(ok))
            inside = bool(col["in_support"][m][0])
            mark = "" if inside else " *"
            cells.append(f"{ok.mean():6.0%} [{lo:.2f},{hi:.2f}]{mark:>2}")
        print(f"  {k:>7} " + " ".join(f"{c:>22}" for c in cells))
    print("\n  * the true size lies outside that arm's support.\n")

    print("  Confidence reported when the answer was wrong\n")
    print(f"  {'arm':>10} {'failures':>9} {'mean conf':>10} {'max conf':>9}")
    for a in arms:
        m = S.where(col, arm=a) & (col["correct"] == 0)
        if m.sum() == 0:
            print(f"  {a:>10} {0:>9} {'-':>10} {'-':>9}")
            continue
        c = col["final_confidence"][m]
        print(f"  {a:>10} {int(m.sum()):>9} {c.mean():>10.3f} {c.max():>9.3f}")

    print("\n  Cost where every arm can succeed (true size 3-6)\n")
    print(f"  {'arm':>10} {'median':>7} {'95% CI':>13} {'recovery':>9}")
    for a in arms:
        m = S.where(col, arm=a) & (col["true_size"] <= 6) & (col["true_size"] >= 3)
        ex = col["n_experiments"][m]
        lo, hi = S.bootstrap_ci(ex, np.median, n_resamples=4000, seed=3)
        print(f"  {a:>10} {np.median(ex):>7.1f} [{lo:>4.0f},{hi:>4.0f}]   "
              f"{col['correct'][m].mean():>8.0%}")

    print(f"\n  Edge guard: posterior mass on the largest supported size > {GUARD}\n")
    print(f"  {'arm':>10} {'tripped':>8} {'of which wrong':>15} "
          f"{'not tripped & wrong':>20}")
    for a in arms:
        m = S.where(col, arm=a)
        trip = col["edge_mass_hi"][m] > GUARD
        wrong = col["correct"][m] == 0
        print(f"  {a:>10} {int(trip.sum()):>8} "
              f"{int((trip & wrong).sum()):>15} {int((~trip & wrong).sum()):>20}")
    print("\n  A guard that works turns silent failures into flagged ones: the"
          "\n  last column is what it still misses.\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
