# Runbook — the overnight grid

Written 8 December 2026 for a scheduled session with nobody watching.
Author of record: Dr. Mashal Saleh Alkhalifah, KACST Institute of Smart Cities.
Sole author. Commits carry his name and email only — no co-author or
contributor trailers of any kind.

## What changed during the afternoon, and why this plan is not the morning's

The morning treated the failure at large candidate counts as a computational
problem and chased it through three fixes. Experiment 21 then computed, in
closed form from the oracle's own constants, the expected colony count of the
best possible pool at each width:

| n | best pool | E[colonies] | pools per colony |
| --- | --- | --- | --- |
| 60 | 60 | 6.10 | 0 |
| 120 | 101 | 0.76 | 1 |
| 250 | 95 | 0.059 | 17 |
| 1000 | 88 | 6.7e-4 | 1,496 |
| 1600 | 87 | 1.6e-4 | 6,408 |

**The 2006-calibrated assay carries no usable signal past about 120
candidates.** The measured accuracy decay — 10/10 at 120, 7/10 at 250, 4/9 at
500, 0/8 at 1000 — tracks that curve exactly. No decoder, no posterior
representation and no search operator can be blamed for it, and none can fix
it.

So the ladder under the gap oracle stops at 120, and the wide-candidate
question moves to the landscape the data actually shows: experiment 13
measured the one-short ratio at 0.77 against the oracle's 0.10, and under a
graded fall-off the same calculation gives about 16 expected colonies at 1600,
the same as at 60. **Signal survives width when the response is graded.**

A two-run probe says the graded ladder still fails at 1600 — but loudly, final
mass 0.001. With signal present and the answer not found, what fails there is
the SEARCH, which is addressable. Hence experiment 23.

## Standing rules for this run

- **Never touch `main`.** All work goes on `scalable-posterior-code`.
- **Read every number back from the file that produced it.** Nothing
  extrapolated, nothing carried from memory, nothing rounded up.
- Report the number of runs each cell actually completed. A short cell is
  reported short, not padded.
- Do not compare two landscapes, or two arms, until every parameter that
  differs between them has been read from the code. Three of 8 December's
  errors were exactly this, including one where a crossover arm came back
  byte-identical to its control because the operator never fired.
- A foreground shell call is cut at about 10 minutes, and a detached
  background process is killed shortly after the reply that started it ends.
  Run the chunks as separate foreground calls. Never detach.

## Chunks, in order

Measured per-run times on a 2-core machine: ~0.5 s at 60 candidates, 1 s at
120, 3-6 s at 250, 10-12 s at 500, 17-20 s at 1000, 27-33 s at 1600.

### A. Experiment 21 — the signal limit (seconds)

```
python3 -u experiments/21_signal_limit.py
```

Closed form, deterministic, nothing to seed. Its table is the figure that
explains every accuracy number in experiments 19 and 22.

### B. Experiment 19 — the gap ladder, stopped where the signal stops

Delete `results/19_particle_ladder.csv` first and re-run, so every cell has the
same 10 runs from the same seeds. The 8 December numbers stay in git history.

```
python3 -u experiments/19_particle_ladder.py --sizes 60,120 --arms inert,confusable --runs 10   # ~1 min
```

Above 120 the gap oracle has no signal, so those rungs measure nothing about
the method. Do not run them.

### C. Experiment 22 — the graded ladder, where signal survives width

```
python3 -u experiments/22_graded_ladder.py --sizes 60,120,250 --arms graded,graded_low --runs 10  # ~4 min
python3 -u experiments/22_graded_ladder.py --sizes 500       --arms graded             --runs 10  # ~2 min
python3 -u experiments/22_graded_ladder.py --sizes 1000      --arms graded             --runs 10  # ~4 min
python3 -u experiments/22_graded_ladder.py --sizes 1600      --arms graded             --runs 10  # ~6 min
```

`graded_low` (rho = 0.40) runs only to 250: it is there to check that a
conclusion is not an artefact of one rho, not to climb.

### D. Experiment 23 — does recombination get the cloud further?

```
python3 -u experiments/23_crossover.py --sizes 250,500 --runs 10   # ~6 min
python3 -u experiments/23_crossover.py --sizes 1000    --runs 10   # ~7 min
```

A three-run probe gave mutation 3/3 at 250 (107-126 experiments) against
crossover 2/3 but at 66-80 experiments when it worked: faster, higher
variance, one outright failure. Ten runs decide it. Report accuracy and cost
separately — an arm that is cheaper when it works and fails more often is not
summarised by either number alone.

### E. Experiment 20 — the phase diagram

Grid: shapes `gap` and `geometric`, rho in {0.10, 0.25, 0.40, 0.55, 0.77,
0.90}, candidate counts 60, 250 and 1000, 5 runs per cell. Both the assumed
shape AND the assumed one-short ratio are set to the oracle's, so the grid
isolates the landscape. Setting only one of the two is the error retracted in
`results/17_19_findings.md`.

```
python3 -u experiments/20_phase_diagram.py --sizes 60       --runs 5            # ~1 min
python3 -u experiments/20_phase_diagram.py --sizes 250      --runs 5            # ~5 min
python3 -u experiments/20_phase_diagram.py --sizes 1000 --shapes gap       --runs 5   # ~9 min
python3 -u experiments/20_phase_diagram.py --sizes 1000 --shapes geometric --runs 5   # ~9 min
```

If a chunk is cut short, split it with `--rhos` and resume from the values the
CSV does not yet hold. Both scripts append, so no cell is redone.

Total estimate: about 55 minutes across twelve calls.

### F. The write-up

Rewrite `results/17_19_findings.md` against the completed CSVs:

- Lead with experiment 21. It reframes everything above it: the wall measured
  in the morning was the assay, not the algorithm.
- Replace the experiment 19 table with the 10-run numbers at 60 and 120, and
  say plainly that the higher rungs were dropped because they measure the
  assay's silence rather than the method.
- Add experiment 22's graded ladder and experiment 23's crossover comparison,
  reporting **accuracy and silent-failure rate separately** for every cell. A
  method that fails loudly is usable with a stopping rule; one that fails
  silently is not, and that distinction is the point.
- Add experiment 20's grid, and say where the measured rho of 0.77 falls
  relative to the safe region.
- Keep the retraction visible. Do not soften or delete it.

### G. Commit and push

Push to `scalable-posterior-code` only. Both the CSVs and the findings note are
authorised for this branch; `main` is not touched and no pull request is
opened.

```
git add results/ experiments/
git -c user.name="Mashal Saleh Alkhalifah" -c user.email="mkhalifah@kacst.gov.sa" commit
git -c push.negotiate=true push origin scalable-posterior-code
```

The session's git proxy will not inject a credential until the repository is in
the session's source set, so call `add_repo` for
`mashal-alkhalifah/yamanaka-replay` with push access before pushing.

## What NOT to do

- Do not open a pull request, merge into `main`, or tag a release.
- Do not push to `mashal-alkhalifah/misbar`. That repository is frozen while
  the ISMB submission is under review; the decision is due 2 March 2027.
- Do not add co-author or "generated by" trailers to any commit.
- Do not rewrite or soften the retraction in the findings note.
- Do not run the gap-oracle ladder above 120 candidates. Experiment 21 settles
  what it would show.
