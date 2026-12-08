# Runbook — the overnight grid

Written 8 December 2026 for a scheduled session with nobody watching.
Author of record: Dr. Mashal Saleh Alkhalifah, KACST Institute of Smart Cities.
Sole author. Commits carry his name and email only — no co-author or
contributor trailers of any kind.

## Why this file exists

Two things in this environment make an unattended run fragile, and both cost
us data on 8 December:

1. A foreground shell call is cut at about 10 minutes.
2. A detached background process is usually killed a few minutes after the
   reply that started it ends.

So the work below is split into chunks that each finish inside a single
foreground call, and every script appends to its CSV and flushes after each
cell. A chunk that dies loses at most the cell it was in.

## Standing rules for this run

- **Never touch `main`.** All work goes on `scalable-posterior-code`.
- **Read every number back from the file that produced it.** Nothing
  extrapolated, nothing carried from memory, nothing rounded up.
- Report the number of runs each cell actually completed. A short cell is
  reported short, not padded.
- Do not compare two landscapes until every parameter that differs between
  them has been read from the code. Both of 8 December's errors were this.

## Chunks, in order

Each line is one foreground call. The estimate is from measured per-run times
on a 2-core machine: about 0.4 s per run at 60 candidates, 2.5 s at 250, 10 s
at 500, 17 s at 1000, 25 s at 1600.

### A. Finish experiment 19 — the ladder at 10 runs per cell

The CSV already on the branch holds the 8 December runs: inert is complete at
60, 120 and 250, short at 500 (9) and 1000 (8), and a 3-run probe at 1600.
Confusable is complete at 60, 120 and 250 and was never run above that.

Delete `results/19_particle_ladder.csv` first and re-run the whole ladder, so
that every cell has the same 10 runs drawn from the same seeds. The 8 December
numbers are preserved in the git history of the branch.

```
python3 -u experiments/19_particle_ladder.py --sizes 60,120,250,500 --arms inert      --runs 10   # ~2.5 min
python3 -u experiments/19_particle_ladder.py --sizes 1000          --arms inert      --runs 10   # ~3 min
python3 -u experiments/19_particle_ladder.py --sizes 1600          --arms inert      --runs 10   # ~4.5 min
python3 -u experiments/19_particle_ladder.py --sizes 60,120,250,500 --arms confusable --runs 10   # ~2.5 min
python3 -u experiments/19_particle_ladder.py --sizes 1000          --arms confusable --runs 10   # ~3 min
python3 -u experiments/19_particle_ladder.py --sizes 1600          --arms confusable --runs 10   # ~4.5 min
```

### B. Experiment 20 — the phase diagram

Grid: shapes `gap` and `geometric`, ρ in {0.10, 0.25, 0.40, 0.55, 0.77, 0.90},
candidate counts 60, 250 and 1000, 5 runs per cell. The searcher's assumed
shape AND its one-short ratio are both set to the oracle's, so this isolates
the landscape. Getting only one of the two right is the error retracted in
`results/17_19_findings.md`.

```
python3 -u experiments/20_phase_diagram.py --sizes 60       --runs 5            # ~1 min
python3 -u experiments/20_phase_diagram.py --sizes 250      --runs 5            # ~5 min
python3 -u experiments/20_phase_diagram.py --sizes 1000 --shapes gap       --runs 5   # ~9 min
python3 -u experiments/20_phase_diagram.py --sizes 1000 --shapes geometric --runs 5   # ~9 min
```

If a 1000-candidate chunk is cut short, split it by ρ with `--rhos` and resume
from the values the CSV does not yet contain. The file appends, so no cell is
redone.

Total estimate: about 45 minutes of compute across ten calls.

### C. The write-up

Rewrite `results/17_19_findings.md` against the completed CSVs:

- Replace the experiment 19 table with the 10-run numbers.
- Replace the retracted hypothesis section with experiment 20's grid. Report
  **accuracy and silent-failure rate separately** for every cell — a method
  that fails loudly is usable with a stopping rule, one that fails silently is
  not, and that distinction is the point of the whole experiment.
- State where the measured ρ of real combinatorial data (0.77, median over 200
  Norman et al. ratios, experiment 13) falls relative to the safe region.
- Keep the retraction visible. Do not quietly delete it.

### D. Commit and push

Push to `scalable-posterior-code` only. Both the CSVs and the findings note are
authorised for this branch; `main` is not touched and no pull request is opened.

```
git add results/19_particle_ladder.csv results/20_phase_diagram.csv results/17_19_findings.md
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
