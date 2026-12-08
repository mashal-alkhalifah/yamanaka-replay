# Experiments 17–23 — scaling the posterior, and what the wall actually was

Dr. Mashal Saleh Alkhalifah · KACST Institute of Smart Cities
Experiments 17–19 run 8 December 2026; experiments 20–23 run overnight
8–9 December 2026. Every number below was read back from the CSV that produced
it. Nothing is extrapolated, and every cell reports the number of runs it
actually completed.

## Experiment 21 — the wall measured in the morning was the assay, not the algorithm

Read this first. It reframes everything below it.

The accuracy decay at large candidate counts had been treated as a
computational problem and chased through three fixes. Experiment 21 computes,
in closed form from the oracle's own constants, the expected colony count of
the **best possible pool** at each width — the most informative experiment any
method could ever choose.

| n | gap: best pool | gap: E[colonies] | pools per colony | graded: E[colonies] |
|---|---|---|---|---|
| 60 | 60 | 6.095 | 0 | 17.108 |
| 120 | 101 | 0.7553 | 1 | 16.456 |
| 250 | 95 | 0.05860 | 17 | 16.123 |
| 500 | 91 | 0.005985 | 167 | 15.971 |
| 1000 | 88 | 6.683e-4 | 1,496 | 15.895 |
| 1600 | 87 | 1.561e-4 | 6,408 | 15.866 |

(`results/21_signal_limit.csv`. Closed form, deterministic, no seeds.)

**Under the 2006 calibration the assay carries no usable signal past about 120
candidates.** At 1600 a single colony costs roughly 6,400 experiments against a
budget of 150. Experiment 19's measured decay — 10/10 at 120, 7/10 at 250,
4/9 at 500, 0/8 at 1000 on 8 December — tracks that curve exactly. No decoder,
no posterior representation and no search operator can be blamed for it, and
none can fix it.

The third column is the consequence that matters: under a **graded** fall-off
at the measured ρ the best pool still yields about 16 expected colonies at
1600, the same as at 60. **Signal survives width when the response is graded.**
That is why the wide-candidate question moves to the graded landscape in
experiment 22, and why a failure there is attributable to the search.

## The problem experiments 17–18 address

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

## Experiment 19 — the gap ladder, stopped where the signal stops

Re-run clean overnight: `results/19_particle_ladder.csv` was deleted first so
every cell carries the same 10 runs from the same seeds. The 8 December file is
in git history.

**The rungs above 120 candidates were deliberately not run.** Experiment 21
settles what they would show: past 120 the 2006-calibrated assay has no signal,
so those cells measure the assay's silence and say nothing about the method.
Climbing them again would have spent the night confirming an
information-theoretic limit.

`inert` = extra candidates have no effect (the published oracle, the direct
extension of experiment 8). `confusable` = extra candidates carry partial
activity drawn from the one-short ratio measured on Norman et al. (median 0.77,
experiment 13), scaled by the decoy count.

| n | arm | runs | correct | **silent failures** | **loud failures** | median experiments | median final mass | mass on failures |
|---|---|---|---|---|---|---|---|---|
| 60 | inert | 10 | 9/10 | **1** | 0 | 14 | 1.000 | 0.9725 |
| 120 | inert | 10 | **10/10** | 0 | 0 | 22.5 | 1.000 | — |
| 60 | confusable | 10 | **0/10** | **10** | 0 | 15 | 1.000 | 1.000–1.000 |
| 120 | confusable | 10 | **0/10** | **10** | 0 | 20 | 0.997 | 0.966–1.000 |

Silent failure = wrong recipe returned at final mass ≥ 0.95, the stopping
threshold of experiment 18. Loud failure = wrong recipe at mass below it, where
a stopping rule would catch the run.

**(a) With confusable decoys the method fails silently at both rungs.** 0/10
correct at 60 and at 120, at median final mass 0.997–1.000. This remains the
severe finding, and it is now measured at full 10 runs on both rungs that carry
signal: experiment 8's scaling result, and the 0.43 growth exponent that the
"the saving survives a bigger candidate list" claim rests on, hold **only
because the published oracle makes extra candidates inert by construction.**
Give the decoys the partial activity that real transcription factors have, and
the framing advantage is gone at the first rung, not at some distant one.

**(b) The "honest wall" claim does not survive the restriction, and is
withdrawn.** The 8 December note read the inert arm as announcing its ignorance
when it failed, citing final mass 0.0006 at 1000 candidates. That mass came
from a rung experiment 21 now shows carries no signal — it is the assay going
quiet, not the method reporting doubt. Within the two rungs that do carry
signal the inert arm fails once, at n = 60, and that one failure is **silent**
(mass 0.9725). One failure in twenty runs is too thin to characterise, so the
only honest statement is that **these data do not show the gap-oracle arm
failing loudly anywhere that it has signal to work with.** Loud failure is
established below, on the graded landscape, where it is the rule rather than a
single observation.

## Experiment 22 — the graded ladder, where signal survives width

The landscape the data actually shows: efficiency ρ^(factors missing), with the
searcher correctly specified for **both** that shape and that ρ (`run_cell`
sets the two together, in one place — see the retraction below for what happens
when only one is set). Particle posterior of experiment 18, 10 runs per cell,
`results/22_graded_ladder.csv`.

| n | arm | ρ | runs | correct | **silent failures** | **loud failures** | median experiments, successes | range, successes | mass on failures |
|---|---|---|---|---|---|---|---|---|---|
| 60 | graded | 0.77 | 10 | **10/10** | 0 | 0 | 40 | 20–88 | — |
| 120 | graded | 0.77 | 10 | **10/10** | 0 | 0 | 78.5 | 34–118 | — |
| 250 | graded | 0.77 | 10 | 8/10 | **0** | **2** | 119 | 66–127 | 0.009–0.038 |
| 500 | graded | 0.77 | 10 | **0/10** | **0** | **10** | — | — | 0.002–0.032 |
| 1000 | graded | 0.77 | 10 | **0/10** | **0** | **10** | — | — | 0.001–0.009 |
| 1600 | graded | 0.77 | 10 | **0/10** | **0** | **10** | — | — | 0.001–0.003 |
| 60 | graded_low | 0.40 | 10 | **10/10** | 0 | 0 | 17 | 13–27 | — |
| 120 | graded_low | 0.40 | 10 | **10/10** | 0 | 0 | 33.5 | 19–41 | — |
| 250 | graded_low | 0.40 | 10 | **10/10** | 0 | 0 | 53.5 | 28–97 | — |

All 60 cells of `graded_low` and `graded` at 60–250 completed; so did every
rung above. No cell is short.

**The ladder holds to 250 candidates and stops between 250 and 500, and it
fails loudly.** Across all 90 runs of experiment 22 there is **not one silent
failure.** Every failure sits at final mass 0.038 or below, more than an order of
magnitude under the 0.95 stopping threshold, and every one of them spent the
full 150-experiment budget. A stopping rule reading final mass would catch
every failed run in this experiment and waste no colony on a wrong recipe.
That is the usable regime: the method is right to 250, and past 250 it says so.

`graded_low` (ρ = 0.40) is a control, not a climb: 10/10 at all three rungs it
was run on, and cheaper than ρ = 0.77 at every one (17 vs 40, 33.5 vs 78.5,
53.5 vs 119). The conclusion is therefore not an artefact of one ρ — but the
cost of a flatter landscape is visibly lower, and the gap widens with n.

**What fails at 500 and above is the search, not the assay.** Experiment 21's
third column puts about 16 expected colonies at the best pool at every one of
these widths. The signal is there; the cloud does not find it. That is what
experiment 23 tests.

## Experiment 23 — does recombination get the cloud further?

Same graded landscape at ρ = 0.77, same oracle, same seeds, same budget. The
only difference between arms is one recombination pass per resampling step
(respectful crossover on fixed-cardinality subsets, child accepted on the same
whole-history likelihood the Metropolis move uses). 10 runs per cell,
`results/23_crossover.csv`.

Accuracy and cost are reported separately, because neither describes this arm
alone:

| n | arm | runs | correct | **silent failures** | **loud failures** | median cost, successes | range, successes | s.d., successes |
|---|---|---|---|---|---|---|---|---|
| 250 | mutation | 10 | 8/10 | 0 | 2 | **119** | 66–127 | 23.1 |
| 250 | crossover | 10 | 8/10 | 0 | 2 | **94.5** | 66–138 | 24.8 |
| 500 | mutation | 10 | **0/10** | 0 | 10 | — | — | — |
| 500 | crossover | 10 | **1/10** | 0 | 9 | 138 | 138–138 | — |
| 1000 | mutation | 10 | 0/10 | 0 | 10 | — | — | — |
| 1000 | crossover | 10 | 0/10 | 0 | 10 | — | — | — |

Cross-check performed before comparing the arms: the `mutation` rows at 250,
500 and 1000 are run-for-run identical to experiment 22's `graded` rows at the
same widths (250: 117, 107, 126, 127, 66, 126, fail, 121, 81, fail). Two
scripts, one code path, same seeds. The crossover arm is **not** identical to
its control — the operator fires, and the failing runs differ (mutation fails
runs 6 and 9 at 250; crossover fails runs 0 and 6).

**Recombination does not extend the ladder, and it is cheaper only in the
median.** At 250 the two arms are level on accuracy, 8/10 each. Crossover's
median cost over its successes is 94.5 experiments against mutation's 119 — a
21% saving — but its spread is wider at both ends: its best run costs 66, the
same as mutation's best, while its worst successful run costs 138 against
mutation's worst of 127, and its s.d. over successes is 24.8 against 23.1. The
three-run probe's reading — "cheaper when it works, fails more often" — is half
confirmed at ten runs: the median saving is real, the higher failure rate is
not. Accuracy is identical.

At 500 crossover gets exactly **one** run of ten through, at 138 experiments
and final mass 0.966. One success in ten is not a working rung; it is evidence
that the landscape at 500 is navigable in principle and that this operator
finds it about a tenth of the time. At 1000 both arms are 0/10. **The 250→500
boundary of experiment 22 is not moved by recombination.**

The failure mode is unchanged and this matters as much as the accuracy: **zero
silent failures in all 60 runs of experiment 23.** Crossover's one anomalous
run is a near-miss at 0.227, still a quarter of the way to the threshold. The
operator does not trade honest failure for speed.

## A hypothesis of mine, mis-tested on 8 December — and the test retracted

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

Experiment 20 sets both, and the verdict reverses. The three-run probe quoted
in the 8 December note (3/3 at 250 on a geometric fall-off at ρ = 0.77, 107–126
experiments against 37 for ρ = 0.10) has now been superseded by the full
five-run grid below, which holds the reversal: **5/5 correct at 250 on the
geometric shape at ρ = 0.77**, median 117 experiments against 40 at ρ = 0.10.
The graded landscape is not a silent-failure trap; it is navigable and roughly
three times more expensive.

The genuinely dangerous cell is a different one, and I had not predicted it: a
**`gap` fall-off with a HIGH one-short ratio**. The full grid confirms this and
sharpens it — see experiment 20. A sharp threshold placed high enough that
one-short pools look nearly as good as the recipe is what defeats a sampled
posterior.

What survives from experiment 19 is the part that did not depend on this test:
with confusable decoys the method fails silently from the first rung. (The
other half of the 8 December reading, the "honest wall" under inert decoys, has
since been withdrawn for a separate reason — see experiment 19 (b) above.)

**Standing rule, recorded after the second such error in two days: I do not
compare two landscapes, or two versions of MISBAR, until I have read from the
code every parameter that differs between them.** Yesterday it was comparing
MISBAR against a crippled copy of itself. Today it was changing one of two
coupled parameters and reading the result as a landscape effect. Tonight's runs
were checked against that rule before any arm was compared: experiment 23's
mutation arm was verified run-for-run against experiment 22's graded arm, and
experiment 20's geometric cells at ρ = 0.77 against the same.

## Experiment 20 — the phase diagram

Both the oracle's fall-off shape and its one-short ratio are set, and the
searcher is specified to match both. Setting only one is the error retracted
above. 5 runs per cell, 180 runs in all, `results/20_phase_diagram.csv`.
Each cell reads `correct / silent`, out of 5.

**`gap` shape** — efficiency 1 at full overlap, ρ one short, 0 below:

| n | ρ=0.10 | ρ=0.25 | ρ=0.40 | ρ=0.55 | ρ=0.77 | ρ=0.90 |
|---|---|---|---|---|---|---|
| 60 | 4 / **1** | 5 / 0 | 5 / 0 | 3 / **2** | 5 / 0 | 5 / 0 |
| 250 | 3 / **2** | 2 / **3** | 4 / **1** | 3 / **2** | 2 / **3** | 4 / **1** |
| 1000 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

**`geometric` shape** — efficiency ρ^(factors missing), gradient everywhere:

| n | ρ=0.10 | ρ=0.25 | ρ=0.40 | ρ=0.55 | ρ=0.77 | ρ=0.90 |
|---|---|---|---|---|---|---|
| 60 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 2 / 0 |
| 250 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | **5 / 0** | 0 / 0 |
| 1000 | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Totals, which are the cleanest statement of the result:

| shape | runs | correct | silent failures | loud failures |
|---|---|---|---|---|
| `gap` | 90 | 45 | **15** | 30 |
| `geometric` | 90 | 53 | **0** | 37 |

**The shape of the response, not its steepness, decides whether a sampled
posterior is safe.** Every silent failure in the grid — 15 of them — is on the
`gap` shape, and 12 of those 15 are at 250 candidates, where the gap shape
produces at least one silent failure at **every one of the six ρ values
tested.** The geometric shape produces none, anywhere, at any ρ or width. It
fails — 37 times — but always below the threshold, where a stopping rule
catches it.

At 1000 candidates both shapes are essentially dead (1 success in 60 runs) and
both die loudly: 0 silent failures, all at final mass ≤ 0.222.

### Where the measured ρ = 0.77 falls

Experiment 13 measured the one-short ratio on Norman et al. at a median of
0.77. On the phase diagram that value sits in two very different places,
and which one applies is a question about the assay, not about the method:

- **On the geometric shape it is inside the safe region, at its edge.** 5/5
  correct at both 60 and 250 with zero silent failures, at a median of 117
  experiments at 250 against 40 at ρ = 0.10 — navigable at about three times
  the cost. But it is the **last** navigable value on that row: ρ = 0.90
  collapses to 0/5 at 250 and 2/5 at 60. The dynamic range at ρ = 0.77 is
  already down to 0.3515 (= 0.77⁴), and at 0.90 there is too little contrast
  between a pool holding none of the recipe and one holding all of it. The
  measured value has little margin above it.
- **On the gap shape it is the worst cell in the grid.** At 250 candidates,
  2/5 correct and **3/5 silent failures** at final mass 0.970–1.000. A sharp
  threshold placed high enough that one-short pools look nearly as good as the
  recipe is exactly what defeats a sampled posterior, and the measured ratio
  is high enough to put us there.

So the safety of the method at the measured ρ turns entirely on whether the
real combinatorial response is graded or threshold-like. Experiment 13 measured
the ratio; it did not measure the shape. **That is the next measurement to
make, and until it is made the honest position is that the method is safe at
ρ = 0.77 only under an assumption that has not been tested.**

## What the night settles, and what it does not

Settled:

- The large-n wall under the published calibration is the assay's information
  limit, not an algorithmic one (experiment 21), so experiment 19's upper rungs
  were dropped rather than re-run.
- On the graded landscape the ladder reaches 250 candidates and stops between
  250 and 500, and it fails loudly there — 0 silent failures in 90 runs
  (experiment 22).
- Recombination does not move that boundary. It saves 21% of the median cost at
  250 with no accuracy change and slightly wider spread, and gets 1 run of 10
  through at 500 (experiment 23).
- Silent failure is a property of the response *shape*: all 15 silent failures
  in the phase diagram are on the `gap` shape, none on `geometric`
  (experiment 20).

Not settled:

- The shape of the real response. The measured ρ = 0.77 is safe on one shape
  and the grid's worst cell on the other.
- Whether a different search operator reaches 500. Crossover's single success
  there says the landscape is navigable and this operator is not enough; it
  does not say what would be.
- Whether the gap-oracle arm fails loudly or silently in its signal-carrying
  range. One failure in twenty runs (silent, mass 0.9725) is too thin to
  characterise, and the 8 December claim resting on the dropped rungs is
  withdrawn.
