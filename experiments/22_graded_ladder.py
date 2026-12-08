#!/usr/bin/env python3
"""
Experiment 22 -- the framing ladder on the landscape the data actually shows.

Experiment 21 establishes that the 2006-calibrated assay carries no usable
signal past about 120 candidates: at 1600 the best possible pool yields 1.6e-4
colonies, so a colony costs roughly 6,400 experiments against a budget of 150.
Experiment 19's accuracy decay tracks that curve exactly. The wall is the
assay, not the algorithm, and no decoder can be blamed for it.

But the 2006 calibration is not what measured combinatorial data looks like.
Experiment 13 found the one-short ratio on Norman et al. to be 0.77, against
the 0.10 the oracle assumes, and under a graded fall-off the same closed-form
calculation gives about 16 expected colonies at 1600 candidates -- the same as
at 60. Signal survives width when the response is graded.

So this is the ladder that can actually be climbed, and the one that bears on
real biology: efficiency rho^(factors missing) with rho taken from measurement,
the searcher correctly specified for that shape AND that rho, carried by the
particle posterior of experiment 18.

Specifying only one of the two is the error retracted in
``results/17_19_findings.md``: on 8 December the shape was set and the ratio
left at 0.10, which measured a misspecified searcher rather than a graded
landscape, and reversed the verdict. ``run_cell`` below sets both, in one
place, and restores them afterwards.

Arms:

``graded``      rho = 0.77, the measured median.
``graded_low``  rho = 0.40, between the two calibrations -- a check that any
                conclusion is not an artefact of one rho.

Writes results/22_graded_ladder.csv, one row per run, appended and flushed so
the ladder can be climbed in chunks that each fit a single foreground call.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

_spec = importlib.util.spec_from_file_location(
    "e19", pathlib.Path(__file__).resolve().parent / "19_particle_ladder.py"
)
e19 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e19)

from yamanaka_replay import ColonyOracle  # noqa: E402
from yamanaka_replay import inference, oracle as oracle_mod  # noqa: E402

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

LADDER = (60, 120, 250, 500, 1000, 1600)
N_RUNS = 10
ARMS = {"graded": 0.77, "graded_low": 0.40}


class GradedOracle(ColonyOracle):
    """Efficiency rho^(factors missing): a gradient at every overlap.

    The pool-size penalty and the Poisson observation noise are untouched, so
    the only departure from ``ColonyOracle`` is the shape of the fall-off.
    """

    def __init__(self, truth, rho, seed=0):
        super().__init__(truth, seed=seed)
        self.rho = float(rho)

    def rate(self, pool):
        pool = set(pool)
        if not pool:
            return 0.0
        k = oracle_mod.RECIPE_SIZE
        missing = k - len(pool & self.truth)
        eff = self.rho ** max(0, missing)
        return self.BASE * eff * np.exp(-self.DECAY * max(0, len(pool) - k))


def run_cell(truth, n, seed, rho):
    """One run with the searcher specified for BOTH the shape and the ratio."""
    prev_shape, prev_p3 = inference.ASSUMED_SHAPE, ColonyOracle.PARTIAL_3
    try:
        inference.set_assumed_shape("geometric")
        ColonyOracle.PARTIAL_3 = rho          # what the searcher assumes
        oracle = GradedOracle(truth, rho, seed=seed)
        return e19.run(truth, n, seed, oracle)
    finally:
        inference.set_assumed_shape(prev_shape)
        ColonyOracle.PARTIAL_3 = prev_p3


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sizes", default=",".join(str(x) for x in LADDER))
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--runs", type=int, default=N_RUNS)
    ap.add_argument("--out", default="22_graded_ladder.csv")
    args = ap.parse_args()
    sizes = [int(x) for x in args.sizes.split(",") if x]
    arms = [a for a in args.arms.split(",") if a]

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / args.out
    fields = ["n_candidates", "arm", "rho", "run", "correct", "n_experiments",
              "final_mass", "silent", "elapsed_s"]
    new = not out.exists()
    t_all = time.time()
    with out.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if new:
            w.writeheader()
        for n in sizes:
            e19.rebind_candidate_count(n)
            rng_truth = np.random.default_rng(12345)
            truths = [
                tuple(sorted(rng_truth.choice(n, size=oracle_mod.RECIPE_SIZE,
                                              replace=False).tolist()))
                for _ in range(args.runs)
            ]
            for arm in arms:
                rho = ARMS[arm]
                for run_i, truth in enumerate(truths):
                    t = time.time()
                    ok, spent, mass = run_cell(truth, n, 1000 * run_i + 7, rho)
                    w.writerow({
                        "n_candidates": n, "arm": arm, "rho": rho, "run": run_i,
                        "correct": int(ok), "n_experiments": spent,
                        "final_mass": round(mass, 4),
                        "silent": int((not ok) and mass >= e19.e18.CONFIDENCE),
                        "elapsed_s": round(time.time() - t, 3),
                    })
                    fh.flush()
                    print(f"  n={n:>5} {arm:<11} run={run_i:>3} ok={int(ok)} "
                          f"exp={spent:>4} mass={mass:.3f} "
                          f"{time.time() - t:.1f}s", flush=True)
    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
