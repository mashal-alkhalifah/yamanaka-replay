#!/usr/bin/env python3
"""
Experiment 20 -- where a sampled posterior is safe, and where it is not.

Experiment 18 showed that a 2000-particle posterior matches the exact one at 24,
48 and 60 candidates while removing the n^4 memory cost. Experiment 19 then
found that it breaks further up the ladder, and that it breaks in two different
ways depending on the landscape:

  * ``gap`` fall-off, rho = 0.10 (the 2006 calibration): efficiency is zero
    below overlap 3, so a particle at overlap 2 feels no force pushing it
    towards 3. The cloud cannot find the recipe -- but it SAYS so. Final
    posterior mass 0.0006 at 1000 candidates.

  * ``geometric`` fall-off, rho = 0.77 (the ratio measured on Norman et al.):
    there is gradient everywhere, but the response then spans only
    0.77^4 = 0.35 to 1.00 across overlaps 0 to 4, and Poisson noise at rates of
    15 to 45 colonies swamps that contrast. The cloud stops in 7 experiments at
    mass 0.999 and is wrong every time.

So the requirement on the landscape is two-sided: enough gradient to climb,
enough contrast to distinguish. An exact posterior needs neither, because it
evaluates every hypothesis; that is the real price of removing the memory wall.

This experiment maps the region where a sampled posterior is safe, over the
grid (fall-off shape, rho, candidate count), and reports two things per cell
that must not be conflated:

``accuracy``        did it recover the recipe
``silent failure``  did it get it wrong while claiming confidence >= 0.95

A method that fails loudly is usable with a stopping rule. A method that fails
silently is not usable at all, which is the lesson of experiment 13.

The searcher's assumed shape is always set to the oracle's true shape, so this
measures the landscape's effect and not misspecification -- experiments 3 and 13
already cover misspecification.

Writes ``results/20_phase_diagram.csv``, one row per run, appended and flushed
so the grid can be covered in chunks that each fit a single foreground call.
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

#: the stopping threshold, taken from experiment 18 through 19 rather than
#: restated here, so the three experiments cannot drift apart
CONFIDENCE = e19.e18.CONFIDENCE

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

SIZES = (60, 250, 1000)
SHAPES = ("gap", "geometric")
#: 0.10 is the 2006 calibration, 0.77 the median measured on Norman et al.
RHOS = (0.10, 0.25, 0.40, 0.55, 0.77, 0.90)
N_RUNS = 5


class ShapedOracle(ColonyOracle):
    """The oracle with its fall-off shape and one-short ratio made explicit.

    ``gap``        efficiency 1 at full overlap, ``rho`` one short, 0 below.
                   This is ``ColonyOracle`` with PARTIAL_3 = rho.
    ``geometric``  efficiency ``rho ** (factors missing)`` -- gradient at every
                   overlap, but a compressed dynamic range at large rho.

    The pool-size penalty and the Poisson observation noise are untouched, so
    the only thing varying across the grid is the shape of the response.
    """

    def __init__(self, truth, shape, rho, seed=0):
        super().__init__(truth, seed=seed)
        if shape not in ("gap", "geometric"):
            raise ValueError("shape must be 'gap' or 'geometric'")
        self.shape = shape
        self.rho = float(rho)

    def rate(self, pool):
        pool = set(pool)
        if not pool:
            return 0.0
        k = oracle_mod.RECIPE_SIZE
        missing = k - len(pool & self.truth)
        if missing <= 0:
            efficiency = 1.0
        elif self.shape == "geometric":
            efficiency = self.rho ** missing
        elif missing == 1:
            efficiency = self.rho
        else:
            efficiency = 0.0
        penalty = np.exp(-self.DECAY * max(0, len(pool) - k))
        return self.BASE * efficiency * penalty

    def dynamic_range(self):
        """Ratio of the overlap-0 rate to the overlap-4 rate, at a fixed pool
        size. This is the quantity the contrast side of the wall depends on, so
        it is recorded per cell rather than inferred later."""
        if self.shape == "geometric":
            return self.rho ** oracle_mod.RECIPE_SIZE
        return 0.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sizes", default=",".join(str(x) for x in SIZES))
    ap.add_argument("--shapes", default=",".join(SHAPES))
    ap.add_argument("--rhos", default=",".join(str(x) for x in RHOS))
    ap.add_argument("--runs", type=int, default=N_RUNS)
    ap.add_argument("--out", default="20_phase_diagram.csv")
    args = ap.parse_args()

    sizes = [int(x) for x in args.sizes.split(",") if x]
    shapes = [x for x in args.shapes.split(",") if x]
    rhos = [float(x) for x in args.rhos.split(",") if x]

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / args.out
    fields = ["n_candidates", "shape", "rho", "run", "correct", "silent",
              "n_experiments", "final_mass", "dynamic_range", "elapsed_s"]
    new = not out.exists()
    t_all = time.time()

    try:
        with out.open("a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            if new:
                w.writeheader()
            for n in sizes:
                e19.rebind_candidate_count(n)
                rng_truth = np.random.default_rng(12345)
                truths = [
                    tuple(sorted(rng_truth.choice(
                        n, size=oracle_mod.RECIPE_SIZE, replace=False).tolist()))
                    for _ in range(args.runs)
                ]
                for shape in shapes:
                    # the searcher assumes the oracle's own shape: this grid is
                    # about the landscape, not about misspecification
                    inference.set_assumed_shape(shape)
                    for rho in rhos:
                        # the searcher's one-short ratio must match too
                        ColonyOracle.PARTIAL_3 = rho
                        for run_i, truth in enumerate(truths):
                            seed = 1000 * run_i + 7
                            orc = ShapedOracle(truth, shape, rho, seed=seed)
                            t = time.time()
                            ok, spent, mass = e19.run(truth, n, seed, orc)
                            silent = int((not ok) and mass >= CONFIDENCE)
                            w.writerow({
                                "n_candidates": n, "shape": shape,
                                "rho": rho, "run": run_i,
                                "correct": int(ok), "silent": silent,
                                "n_experiments": spent,
                                "final_mass": round(mass, 4),
                                "dynamic_range": round(orc.dynamic_range(), 4),
                                "elapsed_s": round(time.time() - t, 3),
                            })
                            fh.flush()
                        print(f"  n={n:>5} {shape:<10} rho={rho:<5} done "
                              f"({time.time() - t_all:.0f}s elapsed)", flush=True)
    finally:
        # leave the library as it was found, so a later import in the same
        # process does not inherit this grid's settings
        ColonyOracle.PARTIAL_3 = 0.10
        inference.set_assumed_shape("gap")

    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
