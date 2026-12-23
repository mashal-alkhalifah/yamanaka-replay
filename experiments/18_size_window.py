#!/usr/bin/env python3
"""
Experiment 18 -- is the latent-size window load-bearing?

Experiment 10 and Figure 4 report that making recipe size latent removes the
silent confident failure of assuming it. They make it latent over sizes 3 to 6.
That range is a prior, and a hard one: every other cardinality has probability
zero, and no evidence revises a zero. It was also chosen by someone who knew
the answer was four.

This asks what the range is worth. Hidden recipes of three to eight factors are
searched under three settings:

``narrow``
    sizes 3-6, mass spread evenly across them. The published setting.
``wide``
    sizes 1-8, mass spread evenly across them.
``wide_geom``
    sizes 1-8 under :func:`geometric_size_prior`, which decays with size rather
    than cutting off, so no supported cardinality is excluded in advance.

Recorded per run: whether the recipe was recovered, what it cost, the
confidence reported at the stop, and the posterior mass left on the smallest
and largest supported sizes. That last column is the guard: a run whose size
mass has piled onto an edge has been pushed against the wall of its own
support, and its answer should be read as "the range is too narrow" rather than
as a recipe.

Proposals per round are held at 60 across all three arms so the comparison is
not confounded by search effort; the library default is 200.

Writes ``results/18_size_window.csv``.
"""

from __future__ import annotations

import argparse
import csv
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from yamanaka_replay.cardinality import (  # noqa: E402
    GeneralOracle, HypothesisSpace, adaptive_design_mixed,
    geometric_size_prior,
)

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"
N_CANDIDATES = 24
N_POOLS = 60
MAX_EXPERIMENTS = 80
TRUE_SIZES = (3, 4, 5, 6, 7, 8)

ARMS = {
    "narrow":    ((3, 4, 5, 6), "flat"),
    "wide":      (tuple(range(1, 9)), "flat"),
    "wide_geom": (tuple(range(1, 9)), "geometric"),
}

#: Built once per worker process; the wide space costs about five seconds.
_SPACES: dict[tuple, HypothesisSpace] = {}


def _space(sizes):
    if sizes not in _SPACES:
        _SPACES[sizes] = HypothesisSpace(N_CANDIDATES, sizes=sizes)
    return _SPACES[sizes]


def run_one(cell):
    arm, true_size, run = cell["arm"], cell["true_size"], cell["run"]
    sizes, prior_kind = ARMS[arm]
    space = _space(sizes)
    prior = (geometric_size_prior(space) if prior_kind == "geometric"
             else space.size_prior())

    rng = np.random.default_rng(900_000 + 1000 * run + true_size)
    truth = set(int(x) for x in
                rng.choice(N_CANDIDATES, size=true_size, replace=False))
    lab = GeneralOracle(truth, seed=run)

    t0 = time.perf_counter()
    found, n_exp, conf, size_post = adaptive_design_mixed(
        lab, space, seed=run, max_experiments=MAX_EXPERIMENTS,
        prior=prior, n_random_pools=N_POOLS)
    elapsed = time.perf_counter() - t0

    lo, hi = min(sizes), max(sizes)
    return {
        "arm": arm, "prior": prior_kind, "true_size": true_size, "run": run,
        "size_lo": lo, "size_hi": hi,
        "in_support": int(lo <= true_size <= hi),
        "correct": int(found == truth),
        "size_correct": int(len(found) == true_size),
        "size_found": len(found),
        "n_experiments": n_exp,
        "final_confidence": round(float(conf), 6),
        "edge_mass_lo": round(float(size_post.get(lo, 0.0)), 6),
        "edge_mass_hi": round(float(size_post.get(hi, 0.0)), 6),
        "hit_budget": int(n_exp >= MAX_EXPERIMENTS),
        "elapsed_s": round(elapsed, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--sizes", default=",".join(map(str, TRUE_SIZES)))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", default="18_size_window.csv")
    args = ap.parse_args()

    arms = args.arms.split(",")
    sizes = tuple(int(x) for x in args.sizes.split(","))
    cells = [{"arm": a, "true_size": s, "run": r}
             for a in arms for s in sizes for r in range(args.runs)]

    print(f"\n  Experiment 18 -- the latent-size window")
    print(f"  arms={arms} true sizes={sizes} runs={args.runs} "
          f"pools={N_POOLS}\n  {len(cells)} runs on {args.workers} workers")
    t0 = time.time()
    rows, step = [], max(1, len(cells) // 20)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, row in enumerate(ex.map(run_one, cells), 1):
            rows.append(row)
            if i % step == 0 or i == len(cells):
                print(f"      {i}/{len(cells)}  ({100 * i // len(cells)}%)")

    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / args.out
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote results/{args.out}  ({len(rows)} rows)")
    print(f"  elapsed {time.time() - t0:.0f}s\n")


if __name__ == "__main__":
    main()
