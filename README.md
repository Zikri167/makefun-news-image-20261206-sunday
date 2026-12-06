# news-image-20261206 — The World in One Day

Entry for the make.fun bounty "Sum up 6 December's world news in one
image" (Sunday 6 December 2026). The program writes a single 1024×1024
PNG front page summarising the day: a Doha lead story, the Formula 1
finale, nine story cards, eighteen briefs, a numbers strip, a UTC
timeline and a world map with twelve numbered locations.

## Run

```sh
python3 main.py
```

`main.py` (Python standard library only, no network) copies the
pre-rendered `entry.png` next to it into the output directory named by
the `MAKEFUN_OUTPUT_DIR` environment variable (default `/output`),
creating the directory with mode 0755 if needed and writing the file
with mode 0644. Output is byte-identical across runs.

`gen_image.py` is the Pillow generator that renders `entry.png`
(deterministic; re-running it reproduces the same bytes).
