"""
More than one recipe works.

The 2006 screen returned four factors, and this project has modelled the task
as finding *the* hidden set. Biology did not oblige. A different quartet --
OCT4, SOX2, NANOG, LIN28 -- reprograms human cells, sharing only two members
with the original; three factors suffice without Myc; family members
substitute; and small molecules alone reach pluripotency with no transcription
factor at all. Yamanaka's four are one solution, not the solution.

Nothing in the rest of this package can represent that. :class:`ColonyOracle`
holds a single ``truth``, the hypothesis space asks which single subset it is,
and ``adaptive_design`` stops when one hypothesis passes a threshold -- a rule
that cannot be satisfied by evidence supporting two recipes equally. The
assumption is not in a parameter where it could be made latent; it is in the
shape of the question.

This module states the assumption and relaxes it:

* :class:`MultiRecipeOracle` answers for several valid recipes at once.
* :func:`credible_set` returns the smallest set of hypotheses carrying a given
  posterior mass, which is what a posterior over a multi-solution problem has
  to say.
* :func:`adaptive_design_sets` stops on that set rather than on one hypothesis.
"""

from __future__ import annotations

import numpy as np

from .inference import (HYPOTHESES, bayes_update, expected_information_gain,
                        uniform_prior)
from .oracle import ColonyOracle, N_CANDIDATES, RECIPE_SIZE
from .strategies import _candidate_pools, structured_pools


class MultiRecipeOracle(ColonyOracle):
    """
    An assay in which any one of several recipes reprograms the cell.

    The rate is driven by the *best* overlap across recipes: a pool containing
    all of any valid recipe gives full efficiency, one short of the nearest
    gives the partial response, and anything further gives nothing. With a
    single recipe this is exactly :class:`ColonyOracle`.
    """

    def __init__(self, recipes, seed: int = 0):
        self.recipes = [frozenset(r) for r in recipes]
        if not self.recipes:
            raise ValueError("at least one recipe")
        super().__init__(self.recipes[0], seed)

    def rate(self, pool) -> float:
        pool = set(pool)
        if not pool:
            return 0.0
        best = max(len(pool & r) for r in self.recipes)
        k = RECIPE_SIZE
        if best >= k:
            efficiency = 1.0
        elif best == k - 1:
            efficiency = self.PARTIAL_3
        else:
            efficiency = 0.0
        penalty = np.exp(-self.DECAY * max(0, len(pool) - k))
        return self.BASE * efficiency * penalty


def credible_set(posterior: np.ndarray, level: float = 0.95):
    """
    The smallest set of hypotheses whose posterior mass reaches ``level``.

    Returns ``(indices, mass)`` with the indices ordered by descending
    posterior. For a problem with one answer this collapses to a single
    hypothesis, which is the published stopping rule; for a problem with two it
    does not, and that is the point.
    """
    order = np.argsort(-posterior)
    csum = np.cumsum(posterior[order])
    n = int(np.searchsorted(csum, level) + 1)
    n = min(n, posterior.size)
    return order[:n], float(csum[n - 1])


def adaptive_design_sets(
    oracle: ColonyOracle,
    seed: int = 0,
    max_experiments: int = 120,
    level: float = 0.95,
    max_set: int = 4,
    n_random_pools: int = 120,
    proposals: str = "structured",
):
    """
    Closed-loop design that stops on a credible *set*, not on one hypothesis.

    Identical to :func:`~.strategies.adaptive_design` except in when it stops:
    here the run ends once the smallest set carrying ``level`` of the posterior
    has at most ``max_set`` members, and that set is what is returned. A
    designer that cannot name one recipe but can narrow the answer to two has
    not failed, and should not be made to spend its budget pretending
    otherwise.

    Returns ``(recipes, n_experiments, mass, set_size)``.
    """
    rng = np.random.default_rng(seed)
    posterior = uniform_prior()
    propose = structured_pools if proposals == "structured" else _candidate_pools

    idx, mass = credible_set(posterior, level)
    while oracle.n_experiments < max_experiments and len(idx) > max_set:
        pools = propose(rng, posterior, n_random_pools)
        pool = max(pools, key=lambda p: expected_information_gain(posterior, p))
        posterior = bayes_update(posterior, pool, oracle.run(pool))
        idx, mass = credible_set(posterior, level)

    return ([set(HYPOTHESES[int(i)]) for i in idx], oracle.n_experiments,
            mass, len(idx))
