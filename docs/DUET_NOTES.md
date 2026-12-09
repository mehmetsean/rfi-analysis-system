# Duet notes

- 2026-12-09: Tests: io.py is the weakest module but PR #19 already adds tests for it, so the new tests cover cite_grammar.py, synth/cites.py, synth/files.py and cli.py instead. Line 41 of synth/rng.py cannot be reached and was left alone.
- 2026-12-09: Speed: cached the template slot split in synth/templates.py. A second cache for the template pool in generate.py was dropped, because tests patch TEMPLATES and a cache would hide the patch.
