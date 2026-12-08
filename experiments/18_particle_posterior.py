#!/usr/bin/env python3
"""
Experiment 18 -- the same adaptive designer on a posterior that does not
enumerate the hypothesis space.

Experiment 17 measured the off-the-shelf alternative: the QGT correlation
estimator removes the memory wall but costs 5-8x more wet-lab experiments,
because it is non-adaptive and because a thresholded response starves a linear
score of gradient. At 24 candidates it is worse than the 2006 protocol.

So the fix is not to replace the decoder. It is to keep the adaptive design --
which is what buys the saving -- and replace only the representation of the
posterior.

The representation
------------------
``K`` weighted particles, each a candidate recipe (a 4-subset). The design step
needs nothing but the five class masses

    m_S[c] = sum of w_h over particles with |S n h| = c,

so expected information gain is computed exactly as in ``inference``, with a
weighted bincount over K particles instead of over C(n,4) hypotheses. Memory is
O(K n), independent of the candidate count.

Degeneracy, and why a plain particle filter is not enough
--------------------------------------------------------
Resampling can only duplicate recipes already in the cloud. With K=2000 out of
C(60,4)=487,635 the true recipe is almost never among the initial draw, so a
plain filter cannot find it -- it would converge confidently to the best of a
bad sample, which is exactly the silent-failure mode experiment 13 warns about.

So each resampling step is followed by a Metropolis rejuvenation move: swap one
element of a particle's recipe for a candidate outside it, and accept with
probability min(1, L(new)/L(old)) where L is the likelihood of the WHOLE
observation history under the searcher's assumed response. This lets the cloud
walk to recipes it never sampled, and it is the discrete analogue of the
tempered-SMC move PASOA uses for continuous parameters.

Arms, same oracle, same hidden recipes, same seeds as experiment 17:

``exact``     the shipped designer, posterior over all C(n,4) recipes.
``particle``  identical design rule, posterior carried by K particles.

The exact arm is the ground truth the approximation is calibrated against. It
is only available where enumeration fits in memory -- which is the whole point.

Writes ``results/18_particle_posterior.csv``, one row per run, flushed as it goes.
"""

from __future__ import annotations

import csv
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from _harness import set_candidate_count  # noqa: E402
from yamanaka_replay import ColonyOracle, adaptive_design  # noqa: E402
from yamanaka_replay import inference, oracle as oracle_mod, strategies  # noqa: E402

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

SIZES = (24, 48, 60)
N_RUNS = 20
K_PARTICLES = 2000
MAX_EXPERIMENTS = 150
#: posterior mass on one recipe at which the designer stops, as in the shipped
#: stopping rule (experiment 7).
CONFIDENCE = 0.95
N_REJUVENATE = 3  # Metropolis sweeps per resampling step
#: held equal across both arms so the proposal budget is not a confound
N_RANDOM_POOLS = 120


# --------------------------------------------------------------- the cloud


class ParticleCloud:
    """K weighted 4-subsets, with the class masses the design step needs."""

    def __init__(self, n_candidates, k, rng, size=K_PARTICLES):
        self.n = n_candidates
        self.k = k
        self.rng = rng
        self.size = size
        self.recipes = np.array(
            [rng.choice(n_candidates, size=k, replace=False) for _ in range(size)]
        )
        self.logw = np.zeros(size)
        self.history = []  # (pool_as_mask, pool_size, observed)

    # ---- membership and overlaps

    def _mask(self):
        m = np.zeros((self.size, self.n), dtype=bool)
        np.put_along_axis(m, self.recipes, True, axis=1)
        return m

    def overlaps(self, pool):
        """|pool n h| for every particle."""
        sel = np.zeros(self.n, dtype=bool)
        sel[list(pool)] = True
        return self._mask()[:, sel].sum(axis=1)

    def weights(self):
        w = np.exp(self.logw - self.logw.max())
        return w / w.sum()

    # ---- the design step: five class masses, nothing else

    def class_mass(self, pool):
        ov = self.overlaps(pool)
        w = self.weights()
        cm = np.bincount(ov, weights=w, minlength=self.k + 1)
        return cm[: self.k + 1]

    def marginal(self):
        """P(factor is in the recipe) under the cloud -- the O(Kn) analogue of
        ``inference.marginal_factor_probability``."""
        return self._mask().T @ self.weights()

    # ---- update

    def observe(self, pool, observed):
        pool_size = len(pool)
        lik = np.array(
            [
                inference.poisson_pmf(inference.expected_rate(c, pool_size))[
                    min(observed, inference._MAX_COUNT)
                ]
                for c in range(self.k + 1)
            ]
        )
        ov = self.overlaps(pool)
        self.logw += np.log(np.maximum(lik[ov], 1e-300))
        sel = np.zeros(self.n, dtype=bool)
        sel[list(pool)] = True
        self.history.append((sel, pool_size, observed))
        if self._ess() < self.size / 2:
            self._resample()
            for _ in range(N_REJUVENATE):
                self._rejuvenate()

    def _ess(self):
        w = self.weights()
        return 1.0 / float((w ** 2).sum())

    def _resample(self):
        idx = self.rng.choice(self.size, size=self.size, p=self.weights())
        self.recipes = self.recipes[idx].copy()
        self.logw = np.zeros(self.size)

    # ---- likelihood of the whole history, for the Metropolis move

    def _loglik(self, recipes):
        total = np.zeros(len(recipes))
        mask = np.zeros((len(recipes), self.n), dtype=bool)
        np.put_along_axis(mask, recipes, True, axis=1)
        for sel, pool_size, observed in self.history:
            ov = mask[:, sel].sum(axis=1)
            lik = np.array(
                [
                    inference.poisson_pmf(inference.expected_rate(c, pool_size))[
                        min(observed, inference._MAX_COUNT)
                    ]
                    for c in range(self.k + 1)
                ]
            )
            total += np.log(np.maximum(lik[ov], 1e-300))
        return total

    def _rejuvenate(self):
        """One Metropolis sweep: swap one element per particle, accept or reject."""
        cur = self.recipes
        cur_ll = self._loglik(cur)
        prop = cur.copy()
        slot = self.rng.integers(0, self.k, size=self.size)
        newel = self.rng.integers(0, self.n, size=self.size)
        np.put_along_axis(prop, slot[:, None], newel[:, None], axis=1)
        # reject proposals that collapsed a recipe to fewer than k distinct items
        ok = np.array([len(set(r.tolist())) == self.k for r in prop])
        prop_ll = np.full(self.size, -np.inf)
        if ok.any():
            prop_ll[ok] = self._loglik(prop[ok])
        accept = (np.log(self.rng.random(self.size)) < (prop_ll - cur_ll)) & ok
        self.recipes[accept] = prop[accept]

    # ---- readout

    def best(self):
        """The most probable recipe and its posterior mass."""
        w = self.weights()
        keys = [tuple(sorted(r.tolist())) for r in self.recipes]
        agg = {}
        for key, wi in zip(keys, w):
            agg[key] = agg.get(key, 0.0) + float(wi)
        top = max(agg, key=agg.get)
        return set(top), agg[top]


# ------------------------------------------------------------ the two arms


def structured_pools_from_marginal(rng, marginal, n, k, n_random):
    """``strategies.structured_pools`` with the per-factor marginal passed in.

    The shipped version derives the marginal from a posterior over all C(n,4)
    hypotheses, which is the thing being removed. Everything below is the same
    code path, so the two arms score the same families of pools and any
    difference is attributable to the posterior representation alone.
    """
    ranked = [int(x) for x in np.argsort(-marginal)]
    pools: list[tuple[int, ...]] = []

    depths = sorted({3, 4, 5, 6, 8, n // 8, n // 4, n // 2, 3 * n // 4})
    for depth in depths:
        if 1 <= depth < n:
            pools.append(tuple(sorted(ranked[:depth])))
            pools.append(tuple(sorted(ranked[depth:])))
    pools.append(tuple(sorted(ranked[1:5])))

    live = [f for f in ranked if marginal[f] > 1e-4] or ranked
    for fraction in (2, 4, 8):
        take = max(1, len(live) // fraction)
        for _ in range(3):
            drop = set(rng.choice(live, size=min(take, len(live)),
                                  replace=False).tolist())
            kept = tuple(sorted(f for f in live if f not in drop))
            if kept:
                pools.append(kept)

    low, high = np.log(k), np.log(n)
    for _ in range(max(0, n_random - len(pools))):
        size = int(round(np.exp(rng.uniform(low, high))))
        size = min(max(size, 2), n - 1)
        pools.append(tuple(sorted(rng.choice(n, size=size, replace=False).tolist())))

    return list(dict.fromkeys(pools))


def run_particle(truth, n, seed):
    rng = np.random.default_rng(seed)
    oracle = ColonyOracle(truth, seed=seed)
    k = oracle_mod.RECIPE_SIZE
    cloud = ParticleCloud(n, k, rng)

    while oracle.n_experiments < MAX_EXPERIMENTS:
        pools = structured_pools_from_marginal(
            rng, cloud.marginal(), n, k, N_RANDOM_POOLS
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
            cond = sum(
                cm[c] * inference._entropy_bits(pmf[c]) for c in range(k + 1)
            )
            eig = inference._entropy_bits(marg) - float(cond)
            if eig > best_eig:
                best_eig, best_pool = eig, pool
        if best_pool is None:
            break
        cloud.observe(best_pool, oracle.run(list(best_pool)))
        guess, mass = cloud.best()
        if mass >= CONFIDENCE:
            return guess == set(truth), oracle.n_experiments, mass
    guess, mass = cloud.best()
    return guess == set(truth), oracle.n_experiments, mass


def run_exact(truth, n, seed):
    oracle = ColonyOracle(truth, seed=seed)
    recovered, spent, mass = adaptive_design(
        oracle,
        seed=seed,
        max_experiments=MAX_EXPERIMENTS,
        confidence=CONFIDENCE,
        n_random_pools=N_RANDOM_POOLS,
        proposals="structured",
    )
    return set(recovered) == set(truth), spent, mass


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / "18_particle_posterior.csv"
    fields = ["n_candidates", "arm", "run", "correct", "n_experiments",
              "final_mass", "elapsed_s"]
    t_all = time.time()
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for n in SIZES:
            set_candidate_count(n)
            rng_truth = np.random.default_rng(12345)
            truths = [
                tuple(sorted(rng_truth.choice(n, size=oracle_mod.RECIPE_SIZE,
                                              replace=False).tolist()))
                for _ in range(N_RUNS)
            ]
            for arm, fn in (("exact", run_exact), ("particle", run_particle)):
                for run, truth in enumerate(truths):
                    t = time.time()
                    ok, spent, mass = fn(truth, n, seed=1000 * run + 7)
                    w.writerow({
                        "n_candidates": n, "arm": arm, "run": run,
                        "correct": int(ok), "n_experiments": spent,
                        "final_mass": round(mass, 4) if mass == mass else "",
                        "elapsed_s": round(time.time() - t, 3),
                    })
                    fh.flush()
                    print(f"  n={n:>3} {arm:<9} run={run:>3} ok={int(ok)} "
                          f"exp={spent:>4} {time.time() - t:.1f}s", flush=True)
    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
