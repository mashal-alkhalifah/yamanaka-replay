# Experiment 17 -- the framing ladder

What the literature filter was worth, measured in wet-lab experiments.

## Question

Of roughly 1,600 human transcription factors, the 2006 study searched 24. That
selection collapsed the four-subset space from about 2.7 x 10^11 hypotheses to
10,626 before any experiment was run, and this project had never priced it. A
reviewer of the RECOMB submission put the point directly: it is unclear how the
prior knowledge the method needs would be obtained in a system nobody has
explored. The ladder answers the measurable half of that objection.

## Design

The hidden recipe is four factors, drawn afresh per replicate, and is embedded
in candidate lists of growing size; the remaining entries are distractors. What
is measured is how the wet-lab cost grows with the size of the list handed to
the designer.

Three choices make the result a *lower* bound on the framing share, deliberately:

* the prior is uniform. A literature-weighted prior is itself framing, so using
  one would smuggle the quantity being measured back into the measurement;
* the recipe size is fixed at four and the designer is told so. Inferring it
  costs more (experiment 10);
* the gap response is set to the measured 0.77 and the designer is told that
  too, so the calibration failure of experiment 13 does not contaminate the
  scaling signal.

Each favours the designer, so the framing share below is the smallest
defensible one. The proposal generator is `structured` (Correction 3a).

## Result

24 replicates per size. The historical column is `2n + 13` by construction.

|   n | median experiments | 95% CI | recovery | censored | historical |
|----:|-------------------:|:------:|---------:|---------:|-----------:|
|  24 |               12.0 | 11--12 |      96% |        0 |         61 |
|  32 |               14.0 | 13--14 |     100% |        0 |         77 |
|  40 |               16.0 | 15--16 |      96% |        0 |         93 |
|  48 |               16.0 | 16--17 |     100% |        0 |        109 |
|  60 |               18.0 | 17--18 |     100% |        0 |        133 |

Growth exponent `b = 0.428`, 95% CI `[0.377, 0.487]`; fitted law
`experiments ~ 3.15 * n^0.428`.

This independently reproduces the `n^0.43` of Correction 3a at a different gap
response, which places the exponent in the designer rather than in the
calibration.

## Extrapolation

| quantity | value |
|---|---|
| predicted cost at n = 1,600 | 74 experiments, `[60, 95]` |
| measured cost at n = 24 | 12 experiments |
| framing multiplier | 6.0x, `[4.9x, 7.7x]` |
| historical protocol at n = 1,600 | 3,213 experiments |

## Reading

Removing the literature filter entirely costs about a factor of six in
experiments, not the blow-up the hypothesis count suggests. Search degrades as
roughly the square root of the candidate count while enumeration grows as its
fourth power, and that gap is the whole result: an unframed search over all
1,600 factors is projected to cost fewer experiments than the historical
protocol spent inside the framed 24.

## What this does not settle

* The fit spans 24--60 and is carried 27-fold beyond its largest measured
  point. It is a projection, not a measurement. The heavy tier (80, 100, 128)
  exists to shorten that reach.
* Recipe size and gap response are both known to the designer here. Neither is
  known in an unexplored system, and both have measured costs elsewhere in this
  repository.
* The oracle is a calibrated model of a selection assay, not an assay.
* The deepest limit is not priced at all: framing decides whether the answer is
  **in the pool**. The ladder always embeds the true recipe, so it measures the
  cost of a larger haystack, never the cost of the needle being absent. A
  candidate list that excludes the recipe cannot be rescued by any amount of
  search, and no experiment in this repository bears on how often that happens.

## Reproducing

```
python experiments/17_framing_ladder.py --tier cheap --runs 24
python analysis/framing.py 17_framing_ladder_cheap.csv
```
