#!/usr/bin/env python3
"""
Experiment 19 -- what happens when more than one recipe works?

Everything else in this repository asks which single subset is the recipe. The
biology says that is the wrong question: OCT4/SOX2/NANOG/LIN28 reprograms human
cells sharing only two members with OCT4/SOX2/KLF4/MYC, three factors suffice
without Myc, and family members substitute. Yamanaka's four are one solution.

The assumption is not in a parameter that could be made latent. It is in the
shape of the question, and in the stopping rule: "stop when one hypothesis
exceeds 0.95" cannot be satisfied by evidence that supports two recipes
equally, so a designer meeting such a system must either spend its whole
budget or be pushed to one of them by noise.

Four oracles, from one valid recipe to two that share nothing, crossed with two
designers: the published one, which stops on a single hypothesis, and
``adaptive_design_sets``, which stops once the smallest set carrying 95% of the
posterior has at most four members and returns that set.

Factor labels are permuted per replicate, so no result depends on which indices
the recipes occupy.

Writes ``results/19_multisolution.csv``.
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

from yamanaka_replay import adaptive_design  # noqa: E402
from yamanaka_replay.multisolution import (  # noqa: E402
    MultiRecipeOracle, adaptive_design_sets)
from yamanaka_replay.oracle import N_CANDIDATES  # noqa: E402

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"
N_POOLS = 120
MAX_EXPERIMENTS = 120
MAX_SET = 4

#: Recipe templates, as positions in a per-replicate permutation of the labels.
ORACLES = {
    "one":        [(0, 1, 2, 3)],
    "two_share3": [(0, 1, 2, 3), (0, 1, 2, 4)],
    "two_share2": [(0, 1, 2, 3), (0, 1, 4, 5)],
    "two_share0": [(0, 1, 2, 3), (4, 5, 6, 7)],
}


def run_one(cell):
    name, designer, run = cell["oracle"], cell["designer"], cell["run"]
    rng = np.random.default_rng(300_000 + run)
    perm = rng.permutation(N_CANDIDATES)
    recipes = [{int(perm[i]) for i in t} for t in ORACLES[name]]
    lab = MultiRecipeOracle(recipes, seed=run)

    t0 = time.perf_counter()
    if designer == "point":
        found, n_exp, conf = adaptive_design(
            lab, seed=run, max_experiments=MAX_EXPERIMENTS,
            n_random_pools=N_POOLS, proposals="structured")
        answers, mass, set_size = [found], conf, 1
    else:
        answers, n_exp, mass, set_size = adaptive_design_sets(
            lab, seed=run, max_experiments=MAX_EXPERIMENTS,
            max_set=int(cell.get("max_set", MAX_SET)),
            n_random_pools=N_POOLS)
    elapsed = time.perf_counter() - t0

    hits = sum(1 for a in answers if a in recipes)
    covered = sum(1 for r in recipes if r in answers)
    return {
        "oracle": name, "designer": designer, "run": run,
        "max_set": int(cell.get("max_set", MAX_SET)),
        "n_recipes": len(recipes),
        "shared": len(recipes[0] & recipes[-1]) if len(recipes) > 1 else 4,
        "n_experiments": n_exp,
        "hit_budget": int(n_exp >= MAX_EXPERIMENTS),
        "set_size": set_size,
        "mass": round(float(mass), 6),
        # every answer returned is a genuine recipe
        "all_valid": int(hits == len(answers)),
        # at least one genuine recipe was named
        "any_valid": int(hits > 0),
        # every genuine recipe was named
        "all_covered": int(covered == len(recipes)),
        "n_covered": covered,
        "elapsed_s": round(elapsed, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=40)
    ap.add_argument("--max-set", type=int, default=MAX_SET,
                    dest="max_set")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", default="19_multisolution.csv")
    args = ap.parse_args()

    cells = [{"oracle": o, "designer": d, "run": r,
              "max_set": args.max_set}
             for o in ORACLES for d in ("point", "set")
             for r in range(args.runs)]
    print(f"\n  Experiment 19 -- more than one recipe")
    print(f"  {len(cells)} runs on {args.workers} workers, "
          f"budget {MAX_EXPERIMENTS}, credible set at most {MAX_SET}")
    t0 = time.time()
    rows, step = [], max(1, len(cells) // 10)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, row in enumerate(ex.map(run_one, cells), 1):
            rows.append(row)
            if i % step == 0 or i == len(cells):
                print(f"      {i}/{len(cells)}  ({100 * i // len(cells)}%)")

    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / args.out).open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"  wrote results/{args.out}  ({len(rows)} rows)")
    print(f"  elapsed {time.time() - t0:.0f}s\n")


if __name__ == "__main__":
    main()
