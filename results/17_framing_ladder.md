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

24 replicates per size on the cheap tier, 20 on the heavy tier. The historical
column is `2n + 13` by construction.

|   n | runs | median experiments | 95% CI | recovery | censored | historical |
|----:|-----:|-------------------:|:------:|---------:|---------:|-----------:|
|  24 |   24 |               12.0 | 11--12 |      96% |        0 |         61 |
|  32 |   24 |               14.0 | 13--14 |     100% |        0 |         77 |
|  40 |   24 |               16.0 | 15--16 |      96% |        0 |         93 |
|  48 |   24 |               16.0 | 16--17 |     100% |        0 |        109 |
|  60 |   24 |               18.0 | 17--18 |     100% |        0 |        133 |
|  80 |   20 |               19.5 | 19--20 |     100% |        0 |        173 |
| 100 |   20 |               20.5 | 20--22 |     100% |        0 |        213 |

Growth exponent `b = 0.367`, 95% CI `[0.340, 0.407]`; fitted law
`experiments ~ 3.90 * n^0.367`.

Extending the ladder from 60 to 100 candidates lowered the exponent and halved
the width of its interval. The `n^0.43` of Correction 3a sits just above the
refitted interval, so the agreement across calibrations is close rather than
exact; the sub-linear growth it was cited for is unaffected, and remains a
property of the designer rather than of the fitted constants.

## Extrapolation

| quantity | value |
|---|---|
| predicted cost at n = 1,600 | 59 experiments, `[52, 69]` |
| measured cost at n = 24 | 12 experiments |
| framing multiplier | 4.7x, `[4.2x, 5.5x]` |
| historical protocol at n = 1,600 | 3,213 experiments |

## Reading

Removing the literature filter entirely costs about a factor of five in
experiments, not the blow-up the hypothesis count suggests. Search degrades as
roughly the square root of the candidate count while enumeration grows as its
fourth power, and that gap is the whole result: an unframed search over all
1,600 factors is projected to cost fewer experiments than the historical
protocol spent inside the framed 24.

## What this does not settle

* The fit spans 24--100 and is carried 16-fold beyond its largest measured
  point. It is a projection, not a measurement. The heavy tier shortened that
  reach from 27-fold but did not close it; `n = 128` was not run, because the
  marginal over `C(128,4)` hypotheses requires a single 10.2 GiB array that the
  run host could not allocate.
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
python experiments/17_framing_ladder.py --sizes 80  --runs 20
python experiments/17_framing_ladder.py --sizes 100 --runs 20
cat results/17_framing_ladder_cheap.csv > results/17_framing_ladder_all.csv
tail -q -n +2 results/17_framing_ladder_n80.csv \
             results/17_framing_ladder_n100.csv >> results/17_framing_ladder_all.csv
python analysis/framing.py 17_framing_ladder_all.csv
```

The heavy sizes need about 4.5 GB each and were run on a single worker; two
workers at `n = 100` exhaust an 8 GB host.
