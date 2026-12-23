# New evidence since the RECOMB 2027 decision

Companion to `REVISION.md`, which lists the text defects. This document holds
the work produced *after* the decision: two measurements that did not exist at
submission, and a self-contained description of the method for a reader at a
new venue. It is written to be attached to a resubmission.

Everything below is reproducible from this repository. Commands are given with
each result.

---

## 1. What the method is

### 1.1 Dependencies

The study runs on `numpy` alone — 1,696 lines across `yamanaka_replay/`, with
`matplotlib` used only for figures. No experimental-design, probabilistic
programming or machine-learning library is used, and the Poisson mass function
is written out in `inference.py`. This is not austerity for its own sake: the
central step is a collapse that general libraries cannot express, so using one
would have cost speed rather than saved effort.

### 1.2 The oracle

A model of the selection assay, returning a Poisson count with rate

```
lambda(S) = B * f(|S n R|) * exp(-delta * max(0, |S| - k))
```

for hidden recipe `R` and tested pool `S`, with `f(k) = 1`, `f(k-1) = rho` and
`f(j) = 0` below. Constants are fitted to the figures of Takahashi and Yamanaka
(2006): `B = 45`, `delta = 0.0357` so a 24-factor pool yields about 22
colonies, and `rho = 0.10` from the partial colony formation reported for
three-of-four pools. The exponential pool-size penalty is why the original
study's ten-factor subset outperformed the full twenty-four.

### 1.3 The designer

Bayesian adaptive experimental design over an exact posterior on every
`k`-subset of the `n` candidates — `C(24,4) = 10,626` at the historical size,
carried in full rather than sampled. Each round scores candidate pools by the
expected mutual information between the recipe and the outcome, runs the best,
and updates.

### 1.4 The collapse, which is the load-bearing idea

The count distribution depends on a hypothesis only through `|S n h|`. Every
hypothesis sharing that overlap is therefore indistinguishable by any
experiment, so both the likelihood and the expected information gain reduce to
a mixture over `k + 1` overlap classes however many hypotheses remain alive.
Choosing an experiment costs the same whether the posterior spans ten
hypotheses or ten thousand.

Section 2 below measures the consequence from the outside and finds the same
exponent twice under different calibrations, which places it in the designer
rather than in the fitted constants.

### 1.5 Latent structure

Three quantities that were fixed are carried as unknowns.

* **Recipe size.** The collapse is indexed by `|h|` as well: hypotheses are all
  subsets of size 3 to 6 (189,750), classes the 22 reachable pairs
  `(|h|, |S n h|)`.
* **Gap response.** Indexed by a discretised assay model, gridded over
  `{0.02, 0.05, 0.10, 0.20, 0.35, 0.55, 0.80, 1.00, 1.25}` — geometric below
  one because the likelihood is far more sensitive to a factor-of-two error at
  0.05 than at 0.8, and extended past one because 29% of measured pairs are
  sub-additive. Stopping is on the recipe marginal with the response integrated
  out.
* **Fall-off shape.** Either `gap`, where efficiency vanishes beyond one missing
  factor, or `geometric`, where it is `rho^(k - |S n h|)`.

### 1.6 Baselines

The historical protocol (`2n + 13` tests, non-adaptive); random pools with
identical Bayesian updating, which isolates selection from inference; a
half-removal search carrying no model beyond a positivity threshold, whose
threshold is set to the geometric mean of the assumed full and gap rates so it
inherits the same calibration error as the designer; and pilot calibration,
which runs a reference recipe and each of its one-short pools (`k + 1 = 5`
tests) and takes the ratio.

### 1.7 Proposals

The original generator draws pools uniformly at sizes 2 to 12 plus short
prefixes of the marginal ranking. The structured generator returns the same
number of pools and adds removal pools, the complement of each ranked prefix
alongside the prefix itself, and random sizes log-uniform on `[k, n]`. Scoring
needs `|S n h|` for every hypothesis; since `|S n h| = |h| - |not-S n h|` it is
counted over whichever side is smaller, which is exact and bounds the work at
`n/2` columns.

### 1.8 Measured data and statistics

Norman et al. (2019) via the scPerturb harmonisation and Joung et al. (2023)
from its combinatorial subset; counts normalised to 10^4 per cell, log1p
transformed, restricted to the 2,000 most variable genes and averaged per
perturbation over conditions with at least 20 cells, giving 237 and 52
conditions. Strategies within an experiment share hidden recipes and noise
seeds, so every comparison is paired: medians for costs, Wilson intervals for
proportions, two-sided paired permutation tests on mean differences (20,000
sign flips), exact McNemar for paired accuracies.

---

## 2. The framing ladder: what the literature filter was worth

**Answers Reviewer 3, point 1** — how the prior knowledge the method needs would
be obtained in a previously unexplored system, and what it would cost.

### Design

The objection's premise is that framing supplies the expensive half of the
problem. The experiment prices it. The hidden recipe is four factors, drawn
afresh per replicate, embedded in candidate lists of growing size; the rest are
distractors. Measured is how the wet-lab cost grows with the size of the list
handed to the designer.

Three choices make the result a *lower* bound on the framing share, each
favouring the designer:

* the prior is uniform, since a literature-weighted prior is itself framing;
* the recipe size is fixed at four and the designer is told so;
* the gap response is set to the measured 0.77 and the designer is told that
  too, so the calibration failure reported in the paper does not contaminate
  the scaling signal.

The planned ladder reached 1,000 candidates. It does not: an exact posterior
over `C(n,4)` hypotheses needs a dense membership matrix, 1.37 GB at `n = 128`
and 4.2 GB at `n = 160`, so exact enumeration caps the ladder near 128. That
limit is itself a documented result of this project, and a sampled posterior
would change the method under test.

### Result

24 replicates per size; the historical column is `2n + 13` by construction.

|   n | median experiments | 95% CI | recovery | historical |
|----:|-------------------:|:------:|---------:|-----------:|
|  24 |               12.0 | 11--12 |      96% |         61 |
|  32 |               14.0 | 13--14 |     100% |         77 |
|  40 |               16.0 | 15--16 |      96% |         93 |
|  48 |               16.0 | 16--17 |     100% |        109 |
|  60 |               18.0 | 17--18 |     100% |        133 |

Growth exponent `b = 0.428`, 95% CI `[0.377, 0.487]`; fitted law
`experiments ~ 3.15 * n^0.428`.

This reproduces the `n^0.43` reported in the paper for structured proposals at
a different gap response (0.77 against 0.10), which places the exponent in the
designer rather than in the calibration.

### Extrapolation

| quantity | value |
|---|---|
| predicted cost at n = 1,600 human transcription factors | 74 experiments `[60, 95]` |
| measured cost at n = 24 | 12 experiments |
| framing multiplier | 6.0x `[4.9x, 7.7x]` |
| historical protocol at n = 1,600 | 3,213 experiments |

### Reading

Removing the literature filter entirely costs about a factor of six in
experiments, not the blow-up the hypothesis count suggests. Search degrades as
roughly the square root of the candidate count while enumeration grows as its
fourth power, and that gap is the result: an unframed search over all 1,600
factors is projected to cost fewer experiments than the historical protocol
spent inside the framed 24.

### Limits, stated

* The fit spans 24 to 60 and is carried 27-fold beyond its largest measured
  point. It is a projection, not a measurement.
* Recipe size and gap response are both known to the designer here; neither is
  known in an unexplored system, and both have measured costs elsewhere in this
  repository.
* The oracle is a calibrated model of a selection assay, not an assay.
* The deepest limit is not priced at all. Framing decides whether the answer is
  **in the pool**. The ladder always embeds the true recipe, so it measures the
  cost of a larger haystack, never the cost of the needle being absent. A
  candidate list that excludes the recipe cannot be rescued by any amount of
  search, and nothing here bears on how often that happens.

```
python experiments/17_framing_ladder.py --tier cheap --runs 24
python analysis/framing.py 17_framing_ladder_cheap.csv
```

Full results and method notes: `results/17_framing_ladder.md`.

---

## 3. Leakage audit: that the answer does not reach the searcher

**Answers an objection not yet raised.** A replay study knows the answer it is
replaying. Reviewer 1's charge that the result is demonstrated on data
simulated from the model itself invites the sharper version: whether the recipe
reaches the searcher at all.

Inspection establishes that no searcher module reads the hidden recipe, but
inspection is not proof — `adaptive_design` holds the oracle object and could
read `oracle.truth` at any time. Three checks make the property enforced.

### 3.1 Blindness, proved by execution

A tripwire oracle forwards what a blind searcher may use — `run`, the
experiment counter, the log — and raises on any read or write of `truth`,
`rate`, or the assay constants `PARTIAL_3`, `BASE` and `DECAY`. Eight full
searches complete against it untouched, and the latent-gap searcher does too.
Were any of them to consult the answer, the audit fails.

### 3.2 Label invariance

Cost must not depend on *which* subset is the truth. A uniform posterior gives
every factor equal marginal mass, so `argsort` returns a fixed arbitrary order
rather than a random one, and the first ranked prefixes are always the same
pools — a genuine non-equivariance in the code.

It has no measurable cost. Over 60 replicates, recipes placed on the head and
on the tail of that order are both marginally cheaper than freshly drawn ones,
by 0.22 and 0.28 experiments at `p = 0.34` and `p = 0.17`. Two opposite
positions showing the same small effect is inconsistent with any dependence on
index position.

### 3.3 Randomised truth

Every experiment in the repository draws a fresh hidden recipe per replicate.
The hidden recipe is therefore not the Yamanaka factors at all, and the
headline median of 6 to 10 experiments is measured across 300 different random
recipes. An algorithm holding one memorised answer cannot produce that.

```
python analysis/test_no_leakage.py
```

### 3.4 What no test can close

Stated here because a reviewer will reach it.

* **The oracle's constants are calibrated on the real experiment's published
  figures.** `B`, `delta` and `rho` derive from measurements taken on the
  correct recipe. This is real leakage of a subtler kind: not of *which
  factors*, but of *how the assay responds*. The paper's answer is to make the
  load-bearing one, `rho`, latent over a nine-point grid.
* **`k = 4` comes from the answer.** The latent-cardinality arm removes it, at a
  measured cost.
* **The 24 candidates come from the answer.** Section 2 prices them: 6.0x.
* **Researcher degrees of freedom.** The proposal generator was changed *after*
  the scaling result was seen to fail, and the change improved the result. No
  code test detects this. The remedy is preregistration, and the honest interim
  measure is to state in the text that the change was posterior to the
  observation.
* **A simulator built by someone who knows the answer** can be wrong in ways
  that favour the answer, and no test inside the simulator detects that. Only
  an external check can.

### 3.5 The strongest evidence is not a test

The paper's measured-data section is the external check. An oracle built over
Norman et al. answers only for conditions the authors actually profiled — 105
singles, 131 pairs, one control — and raises an error for anything unprofiled
rather than interpolating, since interpolation would reinstate the simulation
the construction exists to remove.

What it returned argues against the paper's own framing. A measured one-short
ratio of 0.77 is what makes "profile the singles, then the pairs built from the
best of them" nearly sufficient on that landscape, so the simulated assay — in
which a single factor yields nothing — is the **easier** of the two problems
rather than the harder one.

A framing that produces a conclusion weakening its own headline is stronger
evidence against leakage than any audit written afterwards. It belongs in the
methods as an argument, not in the discussion as a concession.

---

## 4. Mapping to the reviews

| objection | status |
|---|---|
| R3.1 — how prior knowledge is obtained in an unexplored system | measured, section 2: 6.0x `[4.9, 7.7]` |
| R3.1 — and what it would cost in extra experimentation | 12 experiments to 74 `[60, 95]`, section 2 |
| R1 — demonstrated on data simulated from the model itself | external check already in the paper, section 3.5; residual channels listed in 3.4 |
| R1 — group testing for biological sets is not novel | contribution restated as the collapse, section 1.4; text fix A4 in `REVISION.md` |
| fourteen definition and labelling defects | `REVISION.md`, section A |
