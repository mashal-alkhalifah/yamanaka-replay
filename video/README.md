# Explainer video

`misbar-explainer.mp4` — 98 s, 1920x1080, 30 fps, silent, English on screen.
A simplified account of the core algorithm: the assay, the exact posterior,
expected information gain, and the overlap-class collapse. Intended as
supplementary material.

Two things in it are measured rather than illustrated.

* The ten-round trace in the fourth scene is a real run of this library
  against hidden recipe `{2, 7, 13, 19}`, seed 4, kept in `trace.json` with the
  pool, the colony count and the leading hypothesis for each round. The two
  zero-colony rounds are in it.
* The five class sizes in the collapse scene are the exact hypergeometric
  counts for a pool of 14 drawn from 24 with a recipe of 4 — 2.0, 15.8, 38.5,
  34.3 and 9.4 per cent — not the equal fifths a schematic would show.

## Rebuilding

Needs `cairocffi` and `ffmpeg` on the path.

```
python video/render.py all
cd video/out && printf "file '%s'\n" s1_title.mp4 s2_problem.mp4 s3_assay.mp4 \
  s4_historical.mp4 s5_loop.mp4 s6_collapse.mp4 s7_result.mp4 s8_caveat.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy ../misbar-explainer.mp4
```

`python video/render.py stills s6_collapse:13.5` writes one frame for checking
without a full render.
