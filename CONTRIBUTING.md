# Contributing

This is a personal portfolio repo. Outside code contributions are not accepted, but issues and bug reports are welcome. Security problems go through [SECURITY.md](SECURITY.md), not a public issue.

## Run the tests

```
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy --strict src tests benchmarks
pytest --cov=rfikit --cov-report=term-missing --cov-fail-under=90
python scripts/reproduce_readme.py --check
python scripts/make_examples.py --check
```

## Branches and pull requests

Work happens on a short branch off `main`, one change per branch. Open a pull request into `main` and fill in the template. CI (`.github/workflows/ci.yml`) must pass before it is merged. Nothing is pushed to `main` directly.
