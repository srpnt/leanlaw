# Video: what was found

Square (1080×1080, 30 fps, 54 s), in the site's colours. One script, two languages:

```sh
VLANG=hr ./render.sh h final   # out/leanlaw-hr-final.mp4
VLANG=en ./render.sh h final   # out/leanlaw-en-final.mp4
./render.sh l draft            # 540px 15 fps draft
```

Needs Manim CE 0.20 (`MANIM=/path/to/manim`), ffmpeg, and the fonts Source Serif 4 and Inter.
`dots.json` holds the citation indices drawn in the first scene (from `lean/results/kernel-faults.csv.gz`).
Every number and quotation comes from `lean/results/` or the official gazette text. The quoted text stays in
Croatian in both versions. Rendered cuts are in `out/`.
