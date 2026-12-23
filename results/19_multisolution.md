# Experiment 19 -- more than one recipe

What the designer does when its single-answer assumption is false, and where
that assumption actually lives.

## Question

Everything else in this repository asks which single subset is the recipe.
The biology says that is the wrong question. A different quartet reprograms
human cells sharing only two members with the original, three factors suffice
without Myc, and family members substitute. Yamanaka's four are one solution,
not the solution.

The assumption is not in a parameter that could be made latent, as recipe size
and gap response were. It is in the shape of the question, and it surfaces in
the stopping rule: "stop when one hypothesis exceeds 0.95" cannot be satisfied
by evidence supporting two recipes equally.

## Design

Four oracles, from one valid recipe to two that share nothing. A pool
containing all of *any* valid recipe gives full efficiency; one short of the
nearest gives the partial response. Factor labels are permuted per replicate,
so nothing depends on which indices the recipes occupy. 40 replicates, budget
120 experiments, structured proposals.

Two designers. The published one stops on a single hypothesis above 0.95. The
second stops once the smallest set carrying 95% of the posterior has at most
`max_set` members, and returns that set; it was written for this experiment as
the obvious remedy.

## Result

The published designer:

| oracle | named a real recipe | median experiments | spent its budget |
|---|---:|---:|---:|
| one recipe | 100% `[0.91, 1.00]` | 10 | 0% |
| two, sharing 3 | 62% `[0.47, 0.76]` | 10 | 0% |
| two, sharing 2 | 38% `[0.24, 0.53]` | 10 | 0% |
| two, disjoint | 18% `[0.09, 0.32]` | 10 | 0% |

It never named every valid recipe, which follows from returning one answer.
The column that matters is the last: the budget is never exhausted. Faced with
two solutions the designer does not run out of experiments and report
uncertainty. It passes 0.95 on schedule, in the same ten experiments it needs
when there is one answer, and names something that is not a recipe in 82% of
the disjoint runs.

The credible-set rule, which was supposed to fix this:

| oracle | contains at least one real recipe | | all recipes named |
|---|---:|---:|---:|
| | cap 4 | cap 2 | either cap |
| one recipe | 100% | 100% | 100% |
| two, sharing 3 | 60% | 60% | 0% |
| two, sharing 2 | 38% | 38% | 0% |
| two, disjoint | 25% | 22% | 0% |

Against the published designer's 100 / 62 / 38 / 18, that is no improvement at
either cap. Tightening the cap from four to two changed nothing.

## Reading

The remedy failed, and its failure locates the defect.

A stopping rule can only read the posterior it is given, and this posterior is
a distribution over *which single subset is the recipe*, computed under a
likelihood that assumes exactly one exists. When two do, that likelihood is
misspecified: an observation of full colony formation is explained as "the pool
contains the one true recipe", and the mass flows to whichever single subset
best reconciles every observation at once -- which, when the observations come
from two different recipes, is often neither of them. No rule applied
afterwards recovers what the likelihood discarded.

So the single-solution assumption does not live in the stopping rule. It lives
in the hypothesis space and the likelihood, which is why this one cannot be
made latent the way recipe size and gap response were. Making it latent means
hypotheses that are *sets* of subsets, and the space of those is the power set
of 10,626.

This is the same failure as the rest of the repository reports, at its
sharpest: a fixed assumption, an assay that disagrees with it, and a confident
wrong answer delivered on time.

## What this does not settle

* Two recipes of four factors each, in a 24-factor panel. Three or more
  solutions, solutions of different sizes, and solutions that overlap in three
  of four under a different partial response are all unmeasured.
* The oracle takes the best overlap across recipes. A cell in which two
  recipes interfere, or combine, would behave differently.
* What a tractable multi-solution likelihood should be is left open. A mixture
  with a small fixed number of components, or a per-factor necessity model, are
  the obvious candidates and neither is tested here.
* The partial response is the library default of 0.10, not the measured 0.77.

## Reproducing

```
python experiments/19_multisolution.py --runs 40
python analysis/multisolution.py
python experiments/19_multisolution.py --runs 40 --max-set 2 --out 19_multisolution_cap2.csv
python analysis/multisolution.py 19_multisolution_cap2.csv
```
