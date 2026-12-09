# Duet notes

- 2026-12-09: Speed: cached the template slot split in synth/templates.py. A second cache for the template pool in generate.py was dropped, because tests patch TEMPLATES and a cache would hide the patch.
