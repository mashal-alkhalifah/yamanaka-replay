#!/usr/bin/env python3
"""
Experiment 23 -- does recombination get the cloud up the ladder?

Experiment 21 separates two walls that had been confused:

* Under the 2006 calibration the assay carries no signal past about 120
  candidates. That is information-theoretic and no algorithm touches it.
* Under a graded fall-off at the measured rho the signal survives to 1600
  (about 16 expected colonies at the best pool, the same as at 60), yet
  experiment 22's probe still fails there. So with signal present, what fails
  is the SEARCH.

The particle cloud's only move is a Metropolis swap of one element: mutation,
no recombination. On a landscape where a pool must already contain most of the
recipe before it reads differently, a single swap is a blind step. Evolutionary
computation has a name for the missing operator and a reason to expect it to
help here: two particles that each hold two correct elements, but DIFFERENT
ones, can be recombined into one that holds three or four. Mutation reaches
that only by luck.

Subsets of fixed size cannot use ordinary crossover -- the child must still
have exactly K elements -- so this uses the standard respectful form: keep
what both parents share, fill the remaining slots from the symmetric
difference first and from the wider pool only if that runs out. The child is
therefore always a valid K-subset and no repair pass is needed.

Arms, identical in every other respect, same oracle, same seeds, same budget:

``mutation``   the shipped cloud: Metropolis swap only.
``crossover``  the same, plus one recombination pass per resampling step.

Run on the graded landscape, where experiment 21 says the signal is there to
be found, so a failure is attributable to the search and not to the assay.

Writes results/23_crossover.csv.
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


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, pathlib.Path(__file__).resolve().parent / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


e19 = _load("e19", "19_particle_ladder.py")
e22 = _load("e22", "22_graded_ladder.py")

from yamanaka_replay import ColonyOracle  # noqa: E402
from yamanaka_replay import inference, oracle as oracle_mod  # noqa: E402

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"
LADDER = (250, 500, 1000, 1600)
N_RUNS = 10
RHO = 0.77


class RecombiningCloud(e19.e18.ParticleCloud):
    """The cloud of experiment 18 with a recombination pass added."""

    def _recombine(self):
        """Random respectful recombination, fixed cardinality, no repair.

        Pairs are formed by shuffling the cloud. For each pair the child keeps
        the elements both parents hold, then draws the rest from what only one
        of them holds; the wider candidate set is used only if the parents
        together do not supply enough distinct elements. The child replaces the
        less likely parent when its own likelihood over the whole observation
        history is at least as high -- the same acceptance quantity the
        Metropolis move uses, so the two operators cannot disagree about what
        counts as better.
        """
        order = self.rng.permutation(self.size)
        pairs = order[: self.size - self.size % 2].reshape(-1, 2)
        kids, slots = [], []
        for i, j in pairs:
            a, b = set(self.recipes[i].tolist()), set(self.recipes[j].tolist())
            shared = sorted(a & b)
            pool = sorted(a ^ b)
            need = self.k - len(shared)
            if need <= 0:
                continue
            if len(pool) >= need:
                take = self.rng.choice(len(pool), size=need, replace=False)
                child = shared + [pool[t] for t in take]
            else:
                child = shared + pool
                while len(child) < self.k:
                    e = int(self.rng.integers(0, self.n))
                    if e not in child:
                        child.append(e)
            kids.append(sorted(child))
            # the weaker parent is the one the child may replace
            slots.append(int(i if self.logw[i] <= self.logw[j] else j))
        if not kids:
            return
        kids = np.array(kids)
        slots = np.array(slots)
        child_ll = self._loglik(kids)
        parent_ll = self._loglik(self.recipes[slots])
        better = child_ll >= parent_ll
        if better.any():
            self.recipes[slots[better]] = kids[better]

    def _resample(self):
        # The base class resamples on the ESS computed AFTER the weight update,
        # so that decision is not visible from outside ``observe``. Flagging it
        # here is the only reliable way to recombine on exactly the steps the
        # base class rejuvenates on -- checking the ESS before the update fires
        # almost never, which is how the first version of this experiment came
        # back byte-identical to the mutation arm.
        self._resampled = True
        super()._resample()

    def observe(self, pool, observed):
        self._resampled = False
        super().observe(pool, observed)
        if self._resampled:
            self._recombine()
            self.n_recombinations = getattr(self, "n_recombinations", 0) + 1


def run_cell(truth, n, seed, rho, recombine):
    prev_shape, prev_p3 = inference.ASSUMED_SHAPE, ColonyOracle.PARTIAL_3
    try:
        inference.set_assumed_shape("geometric")
        ColonyOracle.PARTIAL_3 = rho
        oracle = e22.GradedOracle(truth, rho, seed=seed)
        rng = np.random.default_rng(seed)
        k = oracle_mod.RECIPE_SIZE
        cls = RecombiningCloud if recombine else e19.e18.ParticleCloud
        cloud = cls(n, k, rng)
        while oracle.n_experiments < e19.e18.MAX_EXPERIMENTS:
            pools = e19.e18.structured_pools_from_marginal(
                rng, cloud.marginal(), n, k, e19.e18.N_RANDOM_POOLS)
            best_pool, best_eig = None, -np.inf
            for p in pools:
                cm = cloud.class_mass(p)
                if cm.sum() <= 0:
                    continue
                pmf = np.vstack([
                    inference.poisson_pmf(inference.expected_rate(c, len(p)))
                    for c in range(k + 1)])
                marg = cm @ pmf
                cond = sum(cm[c] * inference._entropy_bits(pmf[c])
                           for c in range(k + 1))
                e = inference._entropy_bits(marg) - float(cond)
                if e > best_eig:
                    best_eig, best_pool = e, p
            if best_pool is None:
                break
            cloud.observe(best_pool, oracle.run(list(best_pool)))
            guess, mass = cloud.best()
            if mass >= e19.e18.CONFIDENCE:
                return guess == set(truth), oracle.n_experiments, mass
        guess, mass = cloud.best()
        return guess == set(truth), oracle.n_experiments, mass
    finally:  # noqa: E722
        inference.set_assumed_shape(prev_shape)
        ColonyOracle.PARTIAL_3 = prev_p3


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sizes", default=",".join(str(x) for x in LADDER))
    ap.add_argument("--arms", default="mutation,crossover")
    ap.add_argument("--runs", type=int, default=N_RUNS)
    ap.add_argument("--out", default="23_crossover.csv")
    args = ap.parse_args()
    sizes = [int(x) for x in args.sizes.split(",") if x]
    arms = [a for a in args.arms.split(",") if a]

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / args.out
    fields = ["n_candidates", "arm", "run", "correct", "n_experiments",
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
            truths = [tuple(sorted(rng_truth.choice(
                n, size=oracle_mod.RECIPE_SIZE, replace=False).tolist()))
                for _ in range(args.runs)]
            for arm in arms:
                for run_i, truth in enumerate(truths):
                    t = time.time()
                    ok, spent, mass = run_cell(truth, n, 1000 * run_i + 7, RHO,
                                               arm == "crossover")
                    w.writerow({
                        "n_candidates": n, "arm": arm, "run": run_i,
                        "correct": int(ok), "n_experiments": spent,
                        "final_mass": round(mass, 4),
                        "silent": int((not ok) and mass >= e19.e18.CONFIDENCE),
                        "elapsed_s": round(time.time() - t, 3)})
                    fh.flush()
                    print(f"  n={n:>5} {arm:<10} run={run_i:>3} ok={int(ok)} "
                          f"exp={spent:>4} mass={mass:.3f} "
                          f"{time.time() - t:.1f}s", flush=True)
    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
