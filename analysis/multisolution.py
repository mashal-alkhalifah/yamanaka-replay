#!/usr/bin/env python3
"""
Aggregate experiment 19 -- more than one recipe.

Two questions. What the published designer does when its single-answer
assumption is false, and whether stopping on a credible set instead recovers
the answers at a cost worth paying.
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stats as S

LABEL = {"one": "one recipe", "two_share3": "two, sharing 3",
         "two_share2": "two, sharing 2", "two_share0": "two, disjoint"}


def main(filename: str = "19_multisolution.csv") -> None:
    col = S.load(filename)
    order = [o for o in LABEL if (col["oracle"] == o).any()]

    print(f"\n  Experiment 19 -- {filename}\n")

    print("  The published designer: stops on one hypothesis above 0.95\n")
    print(f"  {'oracle':>16} {'named a real recipe':>20} {'median exp':>11} "
          f"{'spent budget':>13}")
    for o in order:
        m = S.where(col, oracle=o, designer="point")
        ok = col["any_valid"][m].astype(int)
        lo, hi = S.wilson_ci(int(ok.sum()), len(ok))
        print(f"  {LABEL[o]:>16} {ok.mean():>9.0%} [{lo:.2f},{hi:.2f}]  "
              f"{np.median(col['n_experiments'][m]):>11.0f} "
              f"{col['hit_budget'][m].mean():>12.0%}")

    print("\n  Of its answers, how many of the valid recipes were named\n")
    print(f"  {'oracle':>16} {'all of them':>12} {'mean named':>11}")
    for o in order:
        m = S.where(col, oracle=o, designer="point")
        print(f"  {LABEL[o]:>16} {col['all_covered'][m].mean():>11.0%} "
              f"{col['n_covered'][m].mean():>11.2f}")

    print("\n  Stopping on a credible set instead\n")
    print(f"  {'oracle':>16} {'median set':>11} {'every answer real':>18} "
          f"{'all recipes named':>18} {'median exp':>11} {'spent budget':>13}")
    for o in order:
        m = S.where(col, oracle=o, designer="set")
        print(f"  {LABEL[o]:>16} {np.median(col['set_size'][m]):>11.0f} "
              f"{col['all_valid'][m].mean():>17.0%} "
              f"{col['all_covered'][m].mean():>18.0%} "
              f"{np.median(col['n_experiments'][m]):>11.0f} "
              f"{col['hit_budget'][m].mean():>12.0%}")

    print("\n  Cost of the set rule where both designers succeed\n")
    for o in order:
        mp = S.where(col, oracle=o, designer="point")
        ms = S.where(col, oracle=o, designer="set")
        d = np.median(col["n_experiments"][ms]) - np.median(col["n_experiments"][mp])
        print(f"  {LABEL[o]:>16} {d:>+6.0f} experiments")
    print()


if __name__ == "__main__":
    main(*sys.argv[1:])
