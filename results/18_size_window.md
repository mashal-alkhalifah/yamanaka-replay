# Experiment 18 -- the latent-size window

What the published range on recipe size is worth, and what widening it costs.

## Question

Experiment 10 and Figure 4 report that making recipe size latent removes the
silent confident failure of assuming it. They make it latent over sizes 3 to 6.
That range is itself a prior, and a hard one: every other cardinality carries
probability zero, and no evidence revises a zero. It was also chosen by someone
who already knew the answer was four.

Three questions follow. What the published window costs in correctness when the
truth lies outside it; what widening the support to sizes 1 to 8 costs in
experiments when the truth lies inside it; and whether the edge-mass guard
separates the two without being told which is which.

## Design

Hidden recipes of three to eight factors are drawn afresh per replicate from 24
candidates and searched under three settings:

`narrow`
: sizes 3--6, mass spread evenly across them. The published setting.

`wide`
: sizes 1--8, mass spread evenly across them.

`wide_geom`
: sizes 1--8 under a geometric size prior, which decays with size rather than
  cutting off, so no supported cardinality is excluded in advance.

Proposals per round are held at 60 across all three arms so the comparison is
not confounded by search effort; the library default is 200. The budget is 80
experiments.

Recorded per run: whether the recipe was recovered, what it cost, the
confidence reported at the stop, and the posterior mass left on the smallest
and largest supported sizes. That last column is the guard: a run whose size
mass has piled onto an edge has been pushed against the wall of its own
support, and its answer should be read as "the range is too narrow" rather than
as a recipe.

## Result

20 replicates per arm and true size; 360 runs in total.

### Recovery rate by true recipe size (Wilson 95%)

| true k | narrow | wide | wide_geom |
|-------:|:-------|:-----|:----------|
| 3 | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` |
| 4 | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` |
| 5 | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` |
| 6 | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` | 100% `[0.84, 1.00]` |
| 7 | 0% `[0.00, 0.16]` * | 100% `[0.84, 1.00]` | 95% `[0.76, 0.99]` |
| 8 | 0% `[0.00, 0.16]` * | 40% `[0.22, 0.61]` | 45% `[0.26, 0.66]` |

`*` the true size lies outside that arm's support.

### Confidence reported when the answer was wrong

| arm | failures | mean conf | max conf |
|---|---:|---:|---:|
| narrow | 40 | 0.670 | 1.000 |
| wide | 12 | 0.052 | 0.464 |
| wide_geom | 12 | 0.007 | 0.038 |

### Cost where every arm can succeed (true size 3--6)

| arm | median | 95% CI | recovery |
|---|---:|:---:|---:|
| narrow | 14.5 | `[12, 16]` | 100% |
| wide | 15.0 | `[12, 17]` | 100% |
| wide_geom | 14.0 | `[12, 16]` | 100% |

### Edge guard: posterior mass on the largest supported size > 0.90

| arm | tripped | of which wrong | not tripped & wrong |
|---|---:|---:|---:|
| narrow | 60 | 40 | 0 |
| wide | 10 | 2 | 10 |
| wide_geom | 9 | 0 | 12 |

## Reading

The window is load-bearing, and widening it is close to free.

Inside the window all three arms recover every recipe, and the cost of widening
the support from four cardinalities to eight is a median of half an experiment
under a flat prior and none at all under the geometric one -- 15.0 and 14.0
against the narrow arm's 14.5, on intervals that overlap almost completely.
Doubling the supported range does not measurably change what the search costs
when the answer is inside it.

Outside the window the narrow arm does not degrade; it fails outright, and it
fails quietly. All 20 seven-factor recipes and all 20 eight-factor recipes were
missed, and every one of the 40 returned a six-factor answer -- the largest size
its prior allows. On seven-factor truths the mean reported confidence was 0.934,
with 19 of 20 runs above 0.90, and only one of the 20 was stopped by the budget
rather than by its own stopping rule. The arm therefore announces a wrong recipe
of the wrong size, at the confidence the stopping rule was built to certify. The
wide arms meet the same truths with 100% and 95% recovery.

At eight factors every arm struggles -- 40% and 45% recovery, with the failures
exhausting the 80-experiment budget -- but the wide arms fail with their
confidence at 0.052 and 0.007 and a maximum of 0.464, which is to say they
report having failed.

The guard separates the two cases, with a caveat in each direction. In the
narrow arm it catches every failure: 40 of 40 flagged, nothing missed. It cannot
distinguish them from success, however, since it also trips on all 20 correct
six-factor runs, whose mass belongs at the top edge; 60 trips for 40 failures is
a flag worth acting on, not a diagnosis. In the wide arms it is close to silent,
missing 10 of 12 and 12 of 12 failures, because an eight-factor failure at the
top of an eight-wide support leaves its mass spread rather than piled. There the
guard is redundant: the near-zero confidence already carries the warning.

One correction to the exploratory runs. A single pair of runs on a four-factor
truth had the wide arm ahead by one experiment, 9 against 10. At 20 replicates
the direction reverses -- wide is half an experiment more expensive than narrow,
not one cheaper -- so widening costs slightly more than those runs suggested.
The difference is well inside the bootstrap intervals and does not change the
conclusion that widening is effectively free; the exploratory figure simply
should not be quoted as a saving. The exploratory confident wrong answer, a
six-factor recipe at 0.969 on a seven-factor truth in the narrow window, sits
squarely inside the replicated distribution rather than at its tail.

## What this does not settle

* Eight factors defeats every arm tested. Recovery at `k = 8` is 40% and 45%
  with the support widened, and the failures are budget exhaustions rather than
  wrong answers. Whether that is the 80-experiment budget, the 60 proposals per
  round, or the 24-candidate pool is not separated here.
* The wide support is still a support. Sizes 1--8 excludes 9 and above exactly
  as hard as 3--6 excludes 7, and the geometric prior decays but is still
  truncated at 8. The experiment shows that a wrong window is expensive and a
  wider one is cheap; it does not establish where a window stops being needed.
* The guard threshold of 0.90 is not tuned. It was fixed before the runs and is
  reported as fixed; no sweep over it was done, and the false-alarm rate in the
  narrow arm is a property of that choice as much as of the arm.
* Recovery is scored as exact set equality. A run that returns three of four
  correct factors counts as a failure here, which is the right accounting for a
  recipe but understates what such a run tells an experimenter.
* The oracle is a calibrated model of a selection assay, not an assay, and the
  true sizes are drawn uniformly from 3 to 8 rather than from any distribution
  of real recipe sizes.

## Reproducing

```
python experiments/18_size_window.py --runs 20
python analysis/window.py
```
