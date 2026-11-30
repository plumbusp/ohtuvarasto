# ohtusvarasto 

[![CI](https://github.com/plumbusp/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/plumbusp/ohtuvarasto/actions/workflows/main.yml)

[![codecov](https://codecov.io/github/plumbusp/ohtuvarasto/graph/badge.svg?token=YXOO9WE821)](https://codecov.io/github/plumbusp/ohtuvarasto)


## Web interface

A basic Flask web interface for the warehouses (create, list, add and take goods).
Warehouses are kept in memory, so they disappear when the server stops.

### Running the application

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14.

```bash
uv sync
uv run python src/app.py
```

Then open <http://127.0.0.1:5000> in your browser.

### Tests and linting

```bash
uv run pytest
uv run pylint src
```
