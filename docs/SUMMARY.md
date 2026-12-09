# rfikit in two minutes

## What it is

rfikit reads an RFI (request for information) export from a construction or utility project and finds the standards each question cites, such as IEEE 80 or IEC 60076-1:2011. Each citation comes back with its position in the text and a normalized key you can count or join on. It is a Python command line tool with no runtime dependencies, plus a static browser demo that runs the same code with Pyodide.

## Why it matters

Engineering teams answer hundreds of RFIs, and many of them turn on a standard. Knowing which standards come up most, and in which questions, usually means reading the log by hand. rfikit does that pass on the user's own machine, so the project text does not have to be uploaded anywhere.

## What is in it

- `src/rfikit/cite.py` and `cite_grammar.py`: the extractor. An anchor scan finds a standards body (IEEE, NESC, IEC, ANSI, ASTM, NEMA), then a grammar per body reads the designation, edition and clause.
- `src/rfikit/synth/`: a seeded generator of labeled synthetic RFIs, with hard negatives (part numbers, room numbers, kVA ratings) and noise (line breaks, odd spacing, misspelled bodies).
- `src/rfikit/evaluate.py` and `metrics.py`: precision and recall at strict span, overlap, full key, base key and clause level, next to two simple baselines.
- `src/rfikit/io.py` and `report.py`: guarded file reading (size, row and field caps, no symlinks) and writers that defuse spreadsheet formulas and escape HTML and Markdown.
- `heldout/`: a small hand written set scored separately from the generator.
- `site/` and `scripts/build_site.py`: the in-browser demo.

## How to run it

```
pip install -e ".[dev]"
rfikit generate --seed 42 --n 600 --out data/
rfikit evaluate data/
rfikit analyze data/input/rfis.csv --out results/
```

## What was checked

- CI runs ruff, `mypy --strict` and pytest on Python 3.11 to 3.14 with a 90 percent coverage gate. On the latest main run the suite had 896 passed and 1 skipped, with 99.56 percent line coverage.
- CI also rebuilds the README numbers, the confidence intervals, the examples folder and the held out set and fails on any difference, and it runs a headless browser test of the demo page.
- The README rates (for example strict precision 0.995 and recall 0.948 on set A) are measured on synthetic data and on the small written set.
- The generate, evaluate and analyze commands above were run on this checkout and finished without errors.

## Limits

- All measured rates come from synthetic RFIs and a small written set, not from real project logs. Expect more misses and false positives on real text.
- Only six standards bodies are handled. Others (NFPA, UL, ASME and so on) are ignored on purpose.
- It finds citations only. It does not say whether a standard applies or what it requires.
- Speed and memory figures come from one machine.
