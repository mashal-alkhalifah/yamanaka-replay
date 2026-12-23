#!/usr/bin/env python3
"""
Aggregate the framing ladder (experiment 17).

Reports, per candidate-list size: the median wet-lab cost with a bootstrap
interval, the recovery rate with a Wilson interval, and how many runs were
censored by the budget. Then fits the growth exponent on the medians and
extrapolates to the full human transcription-factor space, which is the
quantity the whole experiment exists to produce.
"""

from __future__ import annotations

import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stats as S

#: Approximate count of human transcription factors (Lambert et al. 2018).
N_TF = 1600
#: The size of the list Yamanaka actually searched.
N_FRAMED = 24


def main(filename: str = "17_framing_ladder_cheap.csv") -> None:
    col = S.load(filename)
    sizes = sorted(set(int(v) for v in col["n_candidates"]))

    print(f"\n  Framing ladder -- {filename}")
    print("  rho = 0.77 (measured, matched), proposals = structured, "
          "k = 4 fixed, uniform prior\n")
    print(f"  {'n':>5} {'runs':>5} {'median':>7} {'95% CI':>13} "
          f"{'recovery':>9} {'censored':>9} {'historical':>11}")

    med, xs = [], []
    for n in sizes:
        m = S.where(col, n_candidates=n)
        ex = col["n_experiments"][m]
        ok = col["correct"][m].astype(int)
        cens = int(col["hit_budget"][m].sum())
        lo, hi = S.bootstrap_ci(ex, np.median, n_resamples=4000, seed=11)
        wl, wh = S.wilson_ci(int(ok.sum()), len(ok))
        print(f"  {n:>5} {len(ex):>5} {np.median(ex):>7.1f} "
              f"[{lo:>4.0f},{hi:>4.0f}]   {ok.mean():>7.0%}   {cens:>7d}   "
              f"{2 * n + 13:>9d}")
        med.append(float(np.median(ex)))
        xs.append(n)

    xs_a, med_a = np.asarray(xs, float), np.asarray(med, float)
    b = S.loglog_slope(xs_a, med_a)
    a = float(np.exp(np.mean(np.log(med_a) - b * np.log(xs_a))))

    # Uncertainty on the exponent: resample the per-size medians.
    rng = np.random.default_rng(23)
    slopes = []
    for _ in range(4000):
        boot = []
        for n in sizes:
            ex = col["n_experiments"][S.where(col, n_candidates=n)]
            boot.append(float(np.median(rng.choice(ex, size=len(ex)))))
        slopes.append(S.loglog_slope(xs_a, np.asarray(boot, float)))
    blo, bhi = np.percentile(slopes, [2.5, 97.5])

    print(f"\n  growth exponent  b = {b:.3f}   95% CI [{blo:.3f}, {bhi:.3f}]")
    print(f"  fitted law       experiments ~ {a:.2f} * n^{b:.3f}")

    def predict(n, beta):
        return a * n ** beta

    p24, p1600 = predict(N_FRAMED, b), predict(N_TF, b)
    lo1600 = predict(N_TF, blo) * (predict(N_FRAMED, b) / predict(N_FRAMED, blo))
    hi1600 = predict(N_TF, bhi) * (predict(N_FRAMED, b) / predict(N_FRAMED, bhi))

    print(f"\n  extrapolation to all {N_TF} human TFs")
    print(f"    predicted cost at n={N_TF}:  {p1600:.0f} experiments "
          f"[{lo1600:.0f}, {hi1600:.0f}]")
    print(f"    measured  cost at n={N_FRAMED}:  {np.median(col['n_experiments'][S.where(col, n_candidates=N_FRAMED)]):.0f} experiments")
    print(f"    framing multiplier:         {p1600 / p24:.1f}x "
          f"[{lo1600 / p24:.1f}x, {hi1600 / p24:.1f}x]")
    print(f"    historical protocol at {N_TF}: {2 * N_TF + 13} experiments\n")
    print("  The extrapolation is a fit over 24-60 carried 27-fold beyond its")
    print("  largest measured point. It is a projection, not a measurement.\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
