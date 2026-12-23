# Revision plan after the RECOMB 2027 decision

Submission 23, declined. Scores −2, −1, −3 across three reviewers; 510 submissions,
73 accepted. Target for the revision: a journal, not a satellite — see the last
section.

Every defect below was checked against `paper/recomb10.tex`, the submitted
version. Eleven of Reviewer 1's twelve points are valid, and all three of
Reviewer 2's examples are valid. None of them concerns the science: no reviewer
challenged the formulation, the mathematics, or a result. What they describe is
a manuscript that could not be read.

---

## A. Definition and labelling defects (fourteen)

### A1 — Abstract: "61" has no noun

Current: `consumed a documented 61 under a fixed leave-one-out protocol`
Replace: `consumed 61 documented experiments under a fixed leave-one-out protocol`

### A2 — Abstract: "recipe" used before it exists

The abstract uses "recipe" five times and never says what it is. Define it at
first contact, in the opening sentence.

Current: `Finding the few transcription factors that drive a cell-fate conversion is expensive`
Replace: `Finding the few transcription factors --- the \emph{recipe} --- that drive a cell-fate conversion is expensive`

### A3 — Introduction: "budgets are counted in tens"

Current: `so budgets are counted in tens`
Replace: `so an experimental budget is counted in tens of assays, not thousands`

### A4 — The missing first contribution

The gravest of the fourteen, because it tells a reviewer the manuscript was not
read before submission. Paragraph 4 opens "Our second contribution is" and
paragraph 5 "The third contribution is". There is no first. Its content is
present in paragraph 3 but unlabelled.

Append to paragraph 3, before its final sentence:
`Our first contribution is that counterfactual: a replay of the 2006 screen under the assay it actually used, reporting how many experiments an adaptive designer would have needed to reach the same answer.`

### A5 — "colony assay" undefined, and its all-but-one response unjustified

Reviewer 1 asked both what the assay is and why it behaves as claimed. The
second question lands on the paper's own weak point — the response is the
parameter whose assumed value result (4) shows to be wrong by 7.7×. Answer it
in place and signpost the result, rather than leaving the reader to find the
contradiction.

Current: `Our second contribution is a reclassification. The colony assay is not generic combinatorial search: a pool produces colonies efficiently only when it contains all of $R$, weakly when it contains all but one, and not at all otherwise.`

Replace: `Our second contribution is a reclassification. We call the readout described above the \emph{colony assay}: a transduced pool of factors is scored by the number of drug-resistant colonies it yields. It is not generic combinatorial search, because that count behaves in a particular way: a pool produces colonies efficiently only when it contains all of $R$, weakly when it contains all but one, and not at all otherwise. The weak all-but-one response is reported in \citet{takahashi2006} for three-of-four pools; how weak is the parameter $\rho$ of Section~\ref{sec:methods}, and Section~\ref{sec:real} shows the value taken from that report to be wrong by a factor of 7.7 against independent measurement --- which is this paper's fourth result, not an oversight in its second.`

### A6 and A7 — "achievable test count" and the undefined $d$

One sentence fixes both. The manuscript writes $k$ for recipe size throughout
and then $d$ in the bound, without connecting them.

Current: `it supplies a yardstick for the achievable test count, $O(g^2 d \log n)$, and classical algorithms as baselines`
Replace: `it supplies a yardstick --- the number of tests a good algorithm should need, $O(g^2 d \log n)$, where $d$ is the number of defectives in the group-testing sense, here $d = k = |R|$ --- and classical algorithms as baselines`

### A8 — Related work reads as a survey

This is Reviewer 1's one invalid point: the differentiation *is* there, sentence
by sentence. But every contrast sits in a subordinate clause inside a dense
block of citations, so it was not seen. Give the paragraph a topic sentence and
let each contrast start its own sentence.

Insert at the head of `\paragraph{Related work.}`:
`Four literatures bear on this problem. We state our difference from each alongside it.`

### A9 and A10 — $S$ undefined; the Poisson count has no object

$S$ appears in $\lambda(S)$ and is never defined anywhere in the paper. The
word "pool" is used in the introduction but never bound to the symbol.

Current: `The assay returns a Poisson count with rate $\lambda(S) = B\, f(|S \cap R|)\, e^{-\delta \max(0,\,|S|-k)}$`
Replace: `Write $S \subseteq \{1,\dots,n\}$ for the pool of factors transduced in one experiment, and $R$, with $|R| = k$, for the recipe sought. The assay returns a Poisson count of colonies with rate $\lambda(S) = B\, f(|S \cap R|)\, e^{-\delta \max(0,\,|S|-k)}$`

### A11 — Where $k = 4$ comes from, and what $h$ is

The manuscript never states that the 2006 recipe had four factors. The most
famous number in the story is absent, which leaves $k = 4$ unexplained. Two
insertions.

In the introduction, after `Twenty-four candidates were drawn from the literature;`
insert: `the answer proved to be four of them --- Oct4, Sox2, Klf4 and Myc;`

In Inference, current: `The hypothesis space is every $k$-subset of the $n$ candidates, $\binom{24}{4} = 10{,}626$ at the historical size, carried as an exact posterior.`
Replace: `Write $h$ for a candidate recipe, that is, a hypothesis. The hypothesis space is every $k$-subset of the $n$ candidates --- $\binom{24}{4} = 10{,}626$ at the historical $n = 24$ and $k = 4$ --- carried exactly, with no sampling or variational approximation.`

This also settles Reviewer 2's "exact posterior".

### A12 — A hypothesis cannot exceed a number

A category error in the prose, not a wording preference.

Current: `and stop when one hypothesis exceeds 0.95`
Replace: `and stop when the posterior probability of a single hypothesis exceeds 0.95`

### A13 — "pool-size penalty" named only by the definite article

Current (wrapped across two lines in the source): `The pool-size penalty is
why the paper's 10-factor subset outperformed the full 24.`
Replace: `The factor $e^{-\delta \max(0,|S|-k)}$ is a \emph{pool-size penalty}: transducing more factors than the recipe needs lowers the yield. It is why the 10-factor subset of \citet{takahashi2006} outperformed the full 24.`

### A14 — "the count distribution" introduced by reference to nothing

Current: `The count distribution depends on a hypothesis only through $|S \cap h|$`
Replace: `The Poisson count defined above depends on a hypothesis only through the overlap $|S \cap h|$`

### A15 — Add a notation table

None of the above substitutes for one. Place a short table at the head of
Methods covering $n$, $R$, $k$, $S$, $h$, $\lambda$, $B$, $\delta$, $\rho$,
$g$, $u$, $l$, $d$. Two reviewers failed on notation; a table is the cheapest
insurance against a third.

---

## B. Register

Reviewer 3: "The writing style is occasionally overly rhetorical, and the
technical descriptions are highly compressed." Two reviewers could not read the
paper at all. These are the same finding.

The abstract packs five numbered results with their statistics into a single
unbroken paragraph. Phrases such as "the reclassification is load-bearing",
"fails symmetrically and silently" and "a silent failure awaiting a system that
disagrees" argue rather than explain.

For the journal version: one claim per paragraph, the five results as a
displayed list, and every term defined at first use. `misbar/SPEC.md` in the
companion repository is written exactly this way — numbered sections, stated
assumptions, dropped claims recorded. The register is available; it was not
used here.

---

## C. The one objection editing cannot fix

Reviewer 3, point 1: the approach relies on a predefined family of response
models and other fixed parameters, and it is unclear how that knowledge would
be obtained for a previously unexplored biological system, or how much extra
experimentation it would cost. "Without this, the practical significance of the
reported results appears limited."

Reviewer 1 reaches the same place from another direction: group testing for
biological sets is not novel, so the contribution reduces to showing the 2006
protocol was suboptimal — demonstrated on data simulated from the model itself.

Two things answer this, and both now exist where they did not at submission:

1. **Selection in place of assumption.** The shape of the interaction block is
   now chosen from measured sparsity rather than fixed in advance, checked on
   seventeen landscapes across three families. See the companion repository
   `sulam`.
2. **The identification trap.** Trained on orders 1 and 2 alone the design is
   rank-deficient by exactly one at every panel size, and the leak is
   multiplied by $C(|S|,2)$ at prediction time. This is a methodological result
   in its own right.

3. **The framing share, now measured.** The question underneath both
   objections was how much of the discovery was the framing rather than the
   search: giving the designer the 24 literature candidates hands it the
   expensive half of the problem. That share is now priced at **6.0x**, 95% CI
   `[4.9x, 7.7x]` — a projected 74 experiments `[60, 95]` over all 1,600 human
   transcription factors against 12 inside the framed 24, and against 3,213 for
   the historical protocol at that size. The ladder stops at 128 candidates
   rather than the 1,000 first planned, because an exact posterior over
   `C(n,4)` needs 1.37 GB of membership matrix at 128 and 4.2 GB at 160, and a
   sampled posterior would change the method under test.

   Removing the literature filter therefore costs a factor of six, not the
   blow-up the hypothesis count suggests. See `paper/NEW_EVIDENCE.md` section 2
   and `results/17_framing_ladder.md`.

A fourth objection, which no reviewer raised but a new one will, is whether the
answer reaches the searcher at all in a study that replays a known discovery.
That is now machine-enforced rather than merely true: see
`paper/NEW_EVIDENCE.md` section 3, which also lists the leakage channels no
test can close and names the external check already in the paper that answers
them.

---

## D. Venue

Not a RECOMB satellite. RECOMB-Seq, -CG, -Privacy and -Arch do not fit the
subject; RECOMB-CCB would fit only a version reframed onto drug combinations.
The streamlined transfer is real but would carry the same text, and the text is
the defect.

A poster at the main conference remains worth submitting on its own terms: it
costs an abstract, and RECOMB is ranked, which is a stronger case for travel
than the venue declined earlier.

For the paper itself, the criterion learned from the bioRxiv screening applies:
choose by contribution, not by example. The contribution is Bayesian
experimental design and a silent-failure analysis; the example is biology.
Candidates that charge no fee:

- **TMLR** — reviews against whether claims are supported rather than whether
  results are exciting, has no page limit, and publishes careful and negative
  results. The closest match to this paper's actual profile.
- **Bayesian Analysis** (ISBA) — the methodological home of the design
  criterion; slower and more theoretical.
- **Bioinformatics** (OUP) — free on the non-open-access route, and the
  audience that would use the method.

Fix section A first. It is a day's work and it is what cost the submission.
