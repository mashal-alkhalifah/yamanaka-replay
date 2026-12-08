#!/usr/bin/env python3
"""
Experiment 19 -- the framing ladder, climbed with the particle posterior.

Experiment 18 calibrated the particle representation against the exact
posterior where enumeration still fits: 24, 48 and 60 candidates. This climbs
past that wall, to candidate counts where no exact posterior exists on any
machine -- C(1600,4) is 2.7e11 hypotheses, and the design matrix alone would
need about 199,000 GB.

The ladder answers the framing question the first paper could not: Yamanaka's
24 candidates were themselves the product of a prior literature filter, so how
much of the measured saving is the method's and how much was handed to it by
that filter? If the wet-lab cost grows slowly up to the ~1600 human
transcription factors, the saving is the method's.

Two arms for the extra candidates, because the oracle makes them inert by
construction and the real space does not:

``inert``       extra candidates have no effect at all -- the direct extension
                of experiment 8.
``confusable``  extra candidates carry partial activity, so a pool containing
                them reads as if it were closer to the recipe than it is. The
                per-decoy effect is drawn from the one-short ratio MEASURED on
                Norman et al. (median 0.77, experiment 13), scaled down by the
                number of decoys so the landscape stays navigable. This is the
                harder and more faithful arm.

Writes ``results/19_particle_ladder.csv``, one row per run, flushed as it goes.
"""

from __future__ import annotations

import csv
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "e18", pathlib.Path(__file__).resolve().parent / "18_particle_posterior.py"
)
e18 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e18)

from yamanaka_replay import ColonyOracle  # noqa: E402
from yamanaka_replay import inference, oracle as oracle_mod, strategies  # noqa: E402


def rebind_candidate_count(n_candidates: int) -> None:
    """Rebind N_CANDIDATES WITHOUT building the hypothesis tables.

    ``_harness.set_candidate_count`` enumerates all C(n,4) recipes to build
    ``inference.HYPOTHESIS_MASK``. That is the very object this experiment
    exists to remove: at 1600 candidates it would be 2.7e11 rows. The particle
    path never touches it -- ``ParticleCloud`` carries its own membership matrix
    of K rows -- so only the three module constants need rebinding. Any
    accidental call into the exact path will now raise rather than silently use
    a stale 24-candidate mask, which is the failure this guard is here to make
    loud.
    """
    oracle_mod.N_CANDIDATES = n_candidates
    inference.N_CANDIDATES = n_candidates
    strategies.N_CANDIDATES = n_candidates
    inference.HYPOTHESES = None
    inference.HYPOTHESIS_MASK = None
    strategies.HYPOTHESES = None

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

LADDER = (60, 120, 250, 500, 1000, 1600)
N_RUNS = 10
#: measured one-short ratio, Norman et al. -- experiment 13's median
MEASURED_RHO = 0.77


class ConfusableOracle(ColonyOracle):
    """Extra candidates are not inert: each carries a little real activity.

    ``rate`` keeps the recipe's all-or-nothing core and the pool-size penalty,
    and adds a decoy term proportional to how many decoys the pool contains.
    The per-decoy weight is MEASURED_RHO divided by the number of decoys, so
    the total decoy contribution stays comparable across ladder rungs instead
    of swamping the core at 1600 candidates.
    """

    def __init__(self, truth, n_candidates, seed=0):
        super().__init__(truth, seed=seed)
        self.n_candidates = n_candidates
        n_decoy = max(1, n_candidates - len(self.truth))
        self.decoy_weight = MEASURED_RHO / n_decoy

    def rate(self, pool):
        pool = set(pool)
        if not pool:
            return 0.0
        hits = len(pool & self.truth)
        k = oracle_mod.RECIPE_SIZE
        if hits == k:
            efficiency = 1.0
        elif hits == k - 1:
            efficiency = self.PARTIAL_3
        else:
            efficiency = 0.0
        efficiency += self.decoy_weight * len(pool - self.truth)
        penalty = np.exp(-self.DECAY * max(0, len(pool) - k))
        return self.BASE * efficiency * penalty


def run(truth, n, seed, oracle):
    """One adaptive run on a particle posterior, against the given oracle."""
    rng = np.random.default_rng(seed)
    k = oracle_mod.RECIPE_SIZE
    cloud = e18.ParticleCloud(n, k, rng)

    while oracle.n_experiments < e18.MAX_EXPERIMENTS:
        pools = e18.structured_pools_from_marginal(
            rng, cloud.marginal(), n, k, e18.N_RANDOM_POOLS
        )
        best_pool, best_eig = None, -np.inf
        for pool in pools:
            cm = cloud.class_mass(pool)
            if cm.sum() <= 0:
                continue
            pmf = np.vstack(
                [
                    inference.poisson_pmf(inference.expected_rate(c, len(pool)))
                    for c in range(k + 1)
                ]
            )
            marg = cm @ pmf
            cond = sum(cm[c] * inference._entropy_bits(pmf[c]) for c in range(k + 1))
            eig = inference._entropy_bits(marg) - float(cond)
            if eig > best_eig:
                best_eig, best_pool = eig, pool
        if best_pool is None:
            break
        cloud.observe(best_pool, oracle.run(list(best_pool)))
        guess, mass = cloud.best()
        if mass >= e18.CONFIDENCE:
            return guess == set(truth), oracle.n_experiments, mass
    guess, mass = cloud.best()
    return guess == set(truth), oracle.n_experiments, mass


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sizes", default=",".join(str(x) for x in LADDER),
                    help="comma-separated candidate counts")
    ap.add_argument("--arms", default="inert,confusable")
    ap.add_argument("--runs", type=int, default=N_RUNS)
    ap.add_argument("--out", default="19_particle_ladder.csv")
    args = ap.parse_args()
    sizes = [int(x) for x in args.sizes.split(",") if x]
    arms = [x for x in args.arms.split(",") if x]
    n_runs = args.runs

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / args.out
    fields = ["n_candidates", "arm", "run", "correct", "n_experiments",
              "final_mass", "elapsed_s"]
    # append so the ladder can be climbed in chunks that each fit a single
    # foreground call; the header is written only when the file is new.
    new = not out.exists()
    t_all = time.time()
    with out.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if new:
            w.writeheader()
        for n in sizes:
            rebind_candidate_count(n)
            rng_truth = np.random.default_rng(12345)
            truths = [
                tuple(sorted(rng_truth.choice(n, size=oracle_mod.RECIPE_SIZE,
                                              replace=False).tolist()))
                for _ in range(n_runs)
            ]
            for arm in arms:
                for run_i, truth in enumerate(truths):
                    seed = 1000 * run_i + 7
                    oracle = (
                        ColonyOracle(truth, seed=seed)
                        if arm == "inert"
                        else ConfusableOracle(truth, n, seed=seed)
                    )
                    t = time.time()
                    ok, spent, mass = run(truth, n, seed, oracle)
                    w.writerow({
                        "n_candidates": n, "arm": arm, "run": run_i,
                        "correct": int(ok), "n_experiments": spent,
                        "final_mass": round(mass, 4),
                        "elapsed_s": round(time.time() - t, 3),
                    })
                    fh.flush()
                    print(f"  n={n:>5} {arm:<11} run={run_i:>3} ok={int(ok)} "
                          f"exp={spent:>4} {time.time() - t:.1f}s", flush=True)
    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
