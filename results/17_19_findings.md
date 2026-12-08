# Experiments 17–19 — scaling the posterior, and what breaks instead

Dr. Mashal Saleh Alkhalifah · KACST Institute of Smart Cities
Run 8 December 2026. Every number below was read back from the run that produced it.

## The problem these address

The adaptive designer carries an exact posterior over all `C(n,4)` recipes. The
five-overlap-class collapse makes each design step cheap in time, but the
posterior remains a vector of length `C(n,4)`, so memory grows as `n⁴`:

| n | \|H\| = C(n,4) | design matrix |
|---|---|---|
| 60 | 487,635 | 2.36 GB |
| 80 | 1,581,580 | 7.6 GB — exceeds this machine |
| 250 | 158,882,750 | 763 GB |
| 1600 | 2.7e11 | ~199,000 GB |

No machine buys past that. The two experiments below replace the
representation instead.

## Experiment 17 — the off-the-shelf scalable decoder costs too much

The quantitative group testing (QGT) correlation estimator — `score = Aᵗ(y − ȳ)`,
take the top k — has memory and time `O(mn)`, independent of `C(n,4)`.
Non-adaptive Bernoulli(1/2) pooling, size-penalty corrected, 20 runs per cell.

| n | exact posterior | correlation estimator, 95% success |
|---|---|---|
| 24 | **10** experiments, 20/20 | **80** experiments |
| 48 | **13** | ~120 |
| 60 | **15** | **120** (80 experiments → 80% only) |

**Negative.** It buys memory with the expensive currency: 5–8× the wet-lab
experiments, and at 24 candidates it is worse than the 1961-style 2006
protocol itself (80 vs 61). Two causes, both predicted before the run: the
estimator is non-adaptive, and a thresholded response starves a linear score
of gradient because most pools return zero.

## Experiment 18 — a particle posterior matches the exact one where both exist

Same design rule, same proposal families, same oracle, same seeds. The
posterior is carried by K = 2000 weighted 4-subsets; the design step needs only
the five class masses, computed as a weighted bincount over K particles.
Resampling is followed by three Metropolis rejuvenation sweeps (swap one
element, accept on the likelihood of the whole history), without which the
cloud can only ever duplicate recipes it sampled at the start.

| n | arm | correct | median experiments | median seconds |
|---|---|---|---|---|
| 24 | exact | 20/20 | 9 | 0.2 |
| 24 | particle | 20/20 | 10 | 0.2 |
| 48 | exact | 20/20 | 13.5 | 6.7 |
| 48 | particle | 20/20 | **12** | **0.3** |
| 60 | exact | 15/16 | 15 | 25.3 |

**Positive.** At 48 candidates the particle posterior is 22× faster and no more
expensive in experiments, with identical accuracy. Peak memory is 0.07 GB at
1600 candidates — flat in n. The memory wall is gone.

## Experiment 19 — and a statistical wall appears in its place

The framing ladder, particle posterior, 10 runs per cell. `inert` = extra
candidates have no effect (the published oracle, the direct extension of
experiment 8). `confusable` = extra candidates carry partial activity drawn
from the one-short ratio measured on Norman et al. (median 0.77, experiment 13),
scaled by the decoy count.

| n | arm | correct | median experiments | hit the 150 budget | median final mass |
|---|---|---|---|---|---|
| 60 | inert | 9/10 | 14 | 0 | 1.000 |
| 120 | inert | 10/10 | 22 | 0 | 1.000 |
| 250 | inert | 7/10 | 57 | 0 | 1.000 |
| 500 | inert | 4/9 | 145 | 4 | 0.970 |
| 1000 | inert | 0/8 | 150 | 8 | **0.0006** |
| 1600 | inert | 0/3 | 150 | 3 | **0.001** |
| 60 | confusable | **0/10** | 15 | 0 | **1.000** |
| 120 | confusable | **0/10** | 20 | 0 | **0.997** |
| 250 | confusable | **0/10** | 64 | 0 | **0.999** |

(The background job was cut short, so three rungs are short of the planned 10
runs: n=500 has 9, n=1000 has 8, and the n=1600 row is a three-run probe. The
confusable arm was not reached above 250. Nothing is extrapolated — every row
is the runs it says.)

Two results, and the second is the serious one.

**(a) With inert decoys the wall is honest.** Accuracy decays from 10/10 at 120
to 0/8 at 1000, and when it fails the final posterior mass is **0.0006** — the
method *announces its ignorance* rather than committing. Contrast the published
calibration in experiment 13, which fails silently in 97.5% of runs at mean
final confidence 0.991.

**(b) With confusable decoys it fails silently at every rung, including 60.**
0/10 correct at 60, 120 and 250, with median final mass 0.997–1.000. This is
the severe finding: experiment 8's scaling result, and the 0.43 growth exponent
that the whole "the saving survives a bigger candidate list" claim rests on,
hold **only because the oracle makes extra candidates inert by construction.**
Give the decoys the partial activity that real transcription factors have, and
the framing advantage disappears at the first rung.

## A hypothesis of mine, mis-tested the same hour — and the test retracted

**RETRACTED, same day. Read the correction below the table before the table.**

I predicted the inert-arm wall was an absence of likelihood gradient: the
oracle's efficiency is 0 below overlap 3, so a particle at overlap 2 feels no
force pushing it to 3, and the cloud searches blind. The prediction was that a
graded fall-off (`ρ^missing`, gradient everywhere) would recover 1600.

Test: same K, same sweeps, geometric fall-off at the measured ρ = 0.77, three
runs each.

| n | landscape | correct | median experiments | median final mass |
|---|---|---|---|---|
| 250 | threshold, ρ = 0.10 (2006) | 2/3 | 39 | 1.000 |
| 250 | graded, ρ = 0.77 (measured) | **0/3** | 12 | **0.999** |
| 1600 | threshold, ρ = 0.10 | 0/3 | 150 | 0.001 |
| 1600 | graded, ρ = 0.77 | **0/3** | 7 | **0.999** |

### The correction

That table does not measure what its row labels claim, and the conclusion I
drew from it was wrong. The test set the searcher's assumed fall-off SHAPE to
match the oracle, through `inference.set_assumed_shape`, but left the searcher's
one-short ratio at the 2006 value of 0.10 while the oracle used 0.77. So the
graded rows are a **misspecified** searcher, not a graded landscape — and
misspecification is what experiments 3 and 13 already measure. The landscape
effect I claimed to have isolated was never isolated.

Experiment 20 sets both, and the verdict reverses. At 250 candidates with a
geometric fall-off at ρ = 0.77, a correctly specified searcher recovers the
recipe **3/3**, at 107–126 experiments against 37 for ρ = 0.10. The graded
landscape is not a silent-failure trap; it is navigable and roughly three times
more expensive.

The genuinely dangerous cell is a different one, and I had not predicted it: a
**`gap` fall-off with a HIGH one-short ratio**. At 250 candidates with
ρ = 0.77 and the gap shape, 1/3 correct and **2/3 silent failures** at final
mass 0.969–0.993. A sharp threshold placed high enough that one-short pools
look nearly as good as the recipe is what defeats a sampled posterior.

So the two-sided claim above is withdrawn pending experiment 20's full grid.
What survives from experiment 19 is the part that did not depend on this test:
with inert decoys the wall is honest (mass 0.0006 at 1000 candidates), and with
confusable decoys the method fails silently from the first rung.

**Standing rule, recorded after the second such error in two days: I do not
compare two landscapes, or two versions of MISBAR, until I have read from the
code every parameter that differs between them.** Yesterday it was comparing
MISBAR against a crippled copy of itself. Today it was changing one of two
coupled parameters and reading the result as a landscape effect.
