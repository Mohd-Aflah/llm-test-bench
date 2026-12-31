# Contributing

Bug reports, fixes and new tests are welcome. For a security problem, read [SECURITY.md](SECURITY.md) first.

## Set up

You need Python 3.11 or newer and Node.js 20 or newer.

```bash
pip install -e .[dev]
cd web && npm ci --ignore-scripts && cd ..
```

This is enough for the tests. To run a model yourself, see "Run it" in the [README](README.md).

## Test

These are the commands of the Tests workflow. All of them must pass.

```bash
ruff check .
ruff format --check .
pytest
cd web
npm run site -- --check
npm test
npm run build
```

- `ruff format .` formats the Python files.
- `npm run site` writes the documentation pages again. Run it after a change to `README.md` or to a file in `docs/`, or the check fails.
- The tests need no model, no key and no network.

## Changes

- A fix comes with a test that fails without it.
- The files in `runs` come from the Measure workflow. Do not change them by hand, and do not change the numbers in the README that come from them.
- A change to `suites/`, `bench/checks.py` or `bench/models.py` on the main branch makes GitHub run every model again.
- Add a line to the Unreleased part of [CHANGELOG.md](CHANGELOG.md).
