#!/usr/bin/env python3
"""
Experiment 17 -- the framing ladder: how much of the discovery was the framing?

Yamanaka's 24 candidates were not given by nature. They were selected from the
literature, and that selection is the step this project has never priced. Of
the roughly 1,600 human transcription factors, choosing 24 collapses the
four-subset space from about 10^11 to 10,626 -- before a single experiment is
run.

This experiment prices it. The hidden recipe stays fixed at four factors and is
embedded in candidate lists of growing size, the extra entries being
distractors. What is measured is how the wet-lab cost grows with the size of the
list the designer is handed, and therefore what the literature filter was worth
in experiments.

Three choices make the number a *lower* bound on the framing share, deliberately:

* the prior is uniform. A literature-weighted prior is itself framing, so using
  one here would smuggle the quantity being measured back into the measurement;
* the recipe size is fixed at four and the designer is told so. Inferring it
  would cost more, and does (experiment 10);
* the gap response is set to the measured 0.77 and the designer is told that
  too, so the calibration failure of experiment 13 does not contaminate the
  scaling signal.

Each of those favours the designer, so the framing share measured here is the
smallest defensible one.

The historical protocol needs no simulation: it costs 2n + 13 by construction.

Writes ``results/17_framing_ladder.csv``.
"""

from __future__ import annotations

import argparse
import time

import numpy as np

from _harness import run_cells, write_rows

#: The measured gap response (experiment 13), not the inherited 0.10.
MEASURED_RHO = 0.77

#: Held fixed across sizes so cost comparisons are not confounded by the number
#: of proposals scored per round. Same value as experiment 08.
N_POOLS = 120

CHEAP = (24, 32, 40, 48, 60)
HEAVY = (80, 100, 128)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=("cheap", "heavy", "all"), default="cheap")
    ap.add_argument("--sizes", default=None,
                    help="comma-separated sizes, overriding --tier")
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    sizes = (tuple(int(x) for x in args.sizes.split(",")) if args.sizes
             else {"cheap": CHEAP, "heavy": HEAVY, "all": CHEAP + HEAVY}[args.tier])

    cells = [
        {
            "strategy": "adaptive",
            "run": run,
            "n_candidates": n,
            "max_experiments": 400,
            "n_random_pools": N_POOLS,
            "proposals": "structured",
            "partial_3": MEASURED_RHO,
            "assumed_partial_3": MEASURED_RHO,
        }
        for n in sizes
        for run in range(args.runs)
    ]
    print(f"\n  Experiment 17 -- framing ladder, tier={args.tier}, "
          f"sizes={sizes}, runs={args.runs}, rho={MEASURED_RHO}")
    t0 = time.time()
    rows = run_cells(cells, label="framing")
    out = args.out or (f"17_framing_ladder_n{'_'.join(map(str, sizes))}.csv"
                       if args.sizes else f"17_framing_ladder_{args.tier}.csv")
    write_rows(rows, out)
    print(f"  elapsed {time.time() - t0:.0f}s -> results/{out}\n")


if __name__ == "__main__":
    main()
