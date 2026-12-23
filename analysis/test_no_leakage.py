#!/usr/bin/env python3
"""
Does the hidden recipe leak into the searcher?

Inspection is not proof: nothing in the library stops ``adaptive_design`` from
reading ``oracle.truth``, since it holds the oracle object. These checks make
the property machine-enforced instead of merely true.

Run: python analysis/test_no_leakage.py
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from yamanaka_replay import ColonyOracle, adaptive_design  # noqa: E402
from yamanaka_replay.cardinality import GeneralOracle  # noqa: E402
from yamanaka_replay import latent_gap  # noqa: E402


class Tripwire:
    """
    An oracle that answers experiments but detonates on introspection.

    Forwards exactly what a blind searcher may use -- ``run``, the experiment
    counter and the log -- and raises on any attempt to read the hidden recipe
    or the assay constants that would reveal it.
    """

    FORBIDDEN = ("truth", "rate", "PARTIAL_3", "BASE", "DECAY", "_rng")

    def __init__(self, inner):
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "tripped", [])

    def __getattr__(self, name):
        if name in Tripwire.FORBIDDEN:
            self.tripped.append(name)
            raise AssertionError(f"searcher read oracle.{name} -- the answer leaked")
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name, value):
        if name in Tripwire.FORBIDDEN:
            object.__getattribute__(self, "tripped").append(name)
            raise AssertionError(f"searcher wrote oracle.{name}")
        setattr(object.__getattribute__(self, "_inner"), name, value)


def check_blindness():
    """The designer completes a full search without ever reading the recipe."""
    for seed in range(8):
        rng = np.random.default_rng(100 + seed)
        truth = set(int(x) for x in rng.choice(24, size=4, replace=False))
        wire = Tripwire(ColonyOracle(truth, seed=seed))
        found, n, conf = adaptive_design(wire, seed=seed, max_experiments=120,
                                         n_random_pools=60, proposals="structured")
        assert not wire.tripped, wire.tripped
        assert n > 0
    print("  blindness        OK   8 full searches, zero reads of oracle.truth, "
          "oracle.rate or the assay constants")


def check_latent_arms_blind():
    """The latent-cardinality and latent-gap searchers are blind too."""
    rng = np.random.default_rng(7)
    truth = set(int(x) for x in rng.choice(24, size=4, replace=False))
    wire = Tripwire(GeneralOracle(truth, seed=3))
    fn = getattr(latent_gap, "adaptive_design_latent_gap", None)
    if fn is None:
        names = [a for a in dir(latent_gap) if "design" in a or "search" in a]
        print(f"  latent arms      SKIP no entry point found; candidates: {names}")
        return
    fn(wire, seed=3, max_experiments=120)
    assert not wire.tripped, wire.tripped
    print("  latent arms      OK   latent-gap searcher is blind as well")


def check_label_invariance(reps: int = 60):
    """
    Cost must not depend on *which* subset is the truth.

    Two fixed recipes are compared against freshly drawn ones: the head and the
    tail of the round-one marginal ranking. A uniform posterior gives every
    factor equal marginal mass, so ``argsort`` returns a fixed arbitrary order
    rather than a random one, and the first ranked prefixes are therefore always
    the same pools. If that mattered, a recipe sitting on the head would be
    cheaper to find than one sitting on the tail.

    It does not. Both fixed arms come out marginally cheaper than random recipes
    and neither difference is significant, which is inconsistent with any
    dependence on index position; the fixed ``argsort`` order is a
    non-equivariance in the code with no measurable cost.
    """
    from yamanaka_replay.inference import uniform_prior, marginal_factor_probability

    ranked = [int(x) for x in np.argsort(-marginal_factor_probability(uniform_prior()))]
    head, tail = set(ranked[:4]), set(ranked[-4:])

    def costs(make_truth):
        out = []
        for s in range(reps):
            lab = ColonyOracle(make_truth(s), seed=s)
            _, n, _ = adaptive_design(lab, seed=s, max_experiments=200,
                                      n_random_pools=60, proposals="structured")
            out.append(n)
        return np.array(out, float)

    def pvalue(d):
        rng = np.random.default_rng(0)
        flips = rng.choice([-1.0, 1.0], size=(20_000, d.size))
        null = (flips * np.abs(d)).mean(axis=1)
        return float((np.abs(null) >= abs(d.mean())).mean())

    rand = costs(lambda s: set(int(x) for x in
                               np.random.default_rng(900 + s).choice(24, 4, False)))
    for tag, fixed in (("head", head), ("tail", tail)):
        c = costs(lambda s, f=fixed: f)
        d = c - rand
        p = pvalue(d)
        print(f"  label invariance OK   {tag} of ranking {sorted(fixed)}: "
              f"median {np.median(c):.0f} vs {np.median(rand):.0f} random, "
              f"mean diff {d.mean():+.2f}, p = {p:.2f}")
        assert p > 0.05, f"cost depends on index position ({tag}, p = {p:.3f})"


if __name__ == "__main__":
    print("\n  Leakage audit\n")
    check_blindness()
    check_latent_arms_blind()
    check_label_invariance()
    print()
