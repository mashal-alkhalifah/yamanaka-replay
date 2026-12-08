#!/usr/bin/env python3
"""
Experiment 17 -- a decoder that does not enumerate the hypothesis space.

The adaptive designer carries an EXACT posterior over all C(n,4) recipes. The
five-overlap-class collapse makes each design step cheap in TIME, but the
posterior is still a vector of length C(n,4), so the MEMORY grows as n^4:
2.4 GB at 60 candidates, 7.6 at 80, and ~199,000 at the ~1600 human
transcription factors. That is a hard wall, and no machine buys past it.

The quantitative group testing (QGT) literature studies exactly this readout --
a pool returns a (noisy) count of how many defectives it contains -- and its
decoders never enumerate candidate sets. The simplest is the correlation (or
"linear") estimator: score each item by how much signal the pools containing it
returned, then take the top k.

    score = A^T (y - mean(y)),   recipe_hat = argtop_k(score)

Memory O(mn), time O(mn), both independent of C(n,4).

Two things make this NOT a drop-in use of the published estimator, and they are
what this experiment measures:

1.  The published analysis assumes ``y = A x* + noise`` -- the count is LINEAR
    in the overlap. This oracle is not: efficiency is 1 at overlap 4,
    PARTIAL_3 at overlap 3, and 0 below. A thresholded response starves the
    correlation estimator of gradient, because most pools return zero.
2.  The oracle multiplies by a pool-size penalty exp(-DECAY*(|S|-4)). Pools of
    different sizes are therefore not on a common scale. We divide it out. The
    searcher is given the penalty it already assumes in ``inference`` -- the
    same knowledge the exact designer has, so the comparison stays fair.

Arms, all on the same oracle, same hidden recipe, same seeds:

``exact``       the shipped adaptive designer with structured proposals.
``linear``      non-adaptive Bernoulli(1/2) pooling + correlation estimator.
``linear_conf`` the same, then one confirmation round on the top candidates,
                which is the two-stage shape adaptive QGT actually uses.

Writes ``results/17_scalable_decoder.csv``, one row per run, flushed as it goes.
"""

from __future__ import annotations

import csv
import itertools
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from _harness import set_candidate_count  # noqa: E402
from yamanaka_replay import ColonyOracle  # noqa: E402
from yamanaka_replay import oracle as oracle_mod  # noqa: E402

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"

SIZES = (24, 48, 60)
N_RUNS = 20
#: test budgets swept for the non-enumerating arms
BUDGETS = (10, 15, 20, 30, 40, 60, 80, 120)


def size_penalty(pool_size: int) -> float:
    """The pool-size penalty the searcher assumes -- identical to the oracle's."""
    return float(
        np.exp(-ColonyOracle.DECAY * max(0, pool_size - oracle_mod.RECIPE_SIZE))
    )


def correlation_decode(design: np.ndarray, y: np.ndarray, k: int) -> np.ndarray:
    """QGT correlation estimator, size-corrected and centred.

    ``design`` is the (m, n) 0/1 pooling matrix, ``y`` the observed counts.
    Returns the indices of the k highest-scoring items, best first.
    """
    sizes = design.sum(axis=1)
    corrected = y / np.array([size_penalty(int(s)) for s in sizes])
    centred = corrected - corrected.mean()
    score = design.T @ centred
    return np.argsort(-score)[:k], score


def run_linear(truth, n, m, seed, confirm=False):
    """One non-enumerating run on a budget of ``m`` experiments."""
    rng = np.random.default_rng(seed)
    oracle = ColonyOracle(truth, seed=seed)
    k = oracle_mod.RECIPE_SIZE

    m_screen = m if not confirm else max(4, int(round(m * 0.75)))
    design = (rng.random((m_screen, n)) < 0.5).astype(float)
    y = np.array([oracle.run(np.flatnonzero(row).tolist()) for row in design])

    top, score = correlation_decode(design, y, k)
    guess = set(int(i) for i in top)

    if confirm:
        # Two-stage QGT: the screen gives a shortlist, the remaining budget
        # tests k-subsets of it directly -- no model, same shape as MISBAR's
        # stage 2.
        spent = oracle.n_experiments
        left = m - spent
        shortlist = [int(i) for i in np.argsort(-score)[: min(n, k + 4)]]
        best, best_y = None, -1.0
        for subset in itertools.combinations(shortlist, k):
            if oracle.n_experiments - spent >= left:
                break
            val = oracle.run(list(subset))
            if val > best_y:
                best_y, best = val, set(subset)
        if best is not None:
            guess = best

    return guess == set(truth), oracle.n_experiments


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / "17_scalable_decoder.csv"
    fields = ["n_candidates", "arm", "budget", "run", "correct", "n_experiments",
              "elapsed_s"]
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
            for arm, confirm in (("linear", False), ("linear_conf", True)):
                for budget in BUDGETS:
                    for run, truth in enumerate(truths):
                        t = time.time()
                        ok, spent = run_linear(truth, n, budget,
                                               seed=1000 * run + budget,
                                               confirm=confirm)
                        w.writerow({
                            "n_candidates": n, "arm": arm, "budget": budget,
                            "run": run, "correct": int(ok),
                            "n_experiments": spent,
                            "elapsed_s": round(time.time() - t, 4),
                        })
                    fh.flush()
                    print(f"  n={n:>3} {arm:<12} budget={budget:>4}  done",
                          flush=True)
    print(f"  written {out}  elapsed {time.time() - t_all:.0f}s", flush=True)


if __name__ == "__main__":
    main()
