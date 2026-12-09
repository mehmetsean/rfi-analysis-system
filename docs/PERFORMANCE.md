# Performance notes

## rfikit evaluate

What was measured: `rfikit evaluate` on a folder made with `rfikit generate --seed 42 --n 600 --out data/`. Most of its time goes to the leak check, which builds 12,000 synthetic RFIs from the training seeds. In that step every RFI split its template text into slots again, even though there are only 24 templates.

Change: `split_slots` in src/rfikit/synth/templates.py now keeps the result for each template text (functools.cache) and returns a tuple. The output is the same: the evaluate text and a regenerated corpus were compared byte for byte with main.

Machine: a 4-core Intel Xeon 2.30GHz cloud VM, Linux, Python 3.13.

Command: each run starts a new Python process and runs `rfikit evaluate data/`, timed with time.perf_counter. One warm-up run, then 5 runs, median. Done three times, switching between main and this change.

| | round 1 | round 2 | round 3 |
|---|---|---|---|
| before (main) | 1.032 s | 0.985 s | 1.045 s |
| after | 0.928 s | 0.945 s | 0.965 s |

About 8% faster on this machine. Single runs vary by about 5%, so treat it as a small gain.
