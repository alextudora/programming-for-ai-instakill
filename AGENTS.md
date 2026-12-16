# Repository Guidelines

## Project Structure & Module Organization

Application code lives in `app/`, grouped by responsibility: `api/` defines FastAPI routes, `domain/` contains models and feed retrieval/ranking logic, `services/` coordinates search and post operations, `repositories/` handles persistence, `db/` initializes the database, and `adapters/` contains integrations such as the encoder. Put database seeding and evaluation utilities in `scripts/`. Tests are in `tests/`; API and evaluation documentation is in `docs/`; generated evaluation outputs belong in `reports/`.

## Build, Test, and Development Commands

Use Python 3.11 or newer. Install the project and development dependencies with `pip install -e ".[dev,eval]"` (omit `eval` if you do not need evaluation tooling). Run the local API with `uvicorn app.main:app --reload`; check it at `http://localhost:8000/health`. Run tests with `pytest` or `python -m pytest`. Seed the default database with `python scripts/seed_db.py`; prepare MovieLens data with `python scripts/seed_movielens.py`. Run the offline evaluation using `python scripts/evaluate.py` and consult `docs/evaluation-protocol.md` before changing evaluation assumptions.

## Coding Style & Naming Conventions

Follow standard Python style: four spaces per indentation level, `snake_case` for modules, functions, and variables, and `PascalCase` for classes. Keep route handlers in `app/api/`, domain behavior in `app/domain/`, and persistence details behind repositories rather than mixing these concerns. No formatter or linter is configured in `pyproject.toml`; keep changes consistent with adjacent code.

## Testing Guidelines

Tests use pytest and are named `test_*.py`, with test functions named `test_*`. Add or update focused tests for route behavior, feed ranking/retrieval, and evaluation changes. Run the full suite with `pytest` before submitting. Keep evaluation protocol changes, implementation, and report updates consistent.

## Commit & Pull Request Guidelines

Recent commits use concise, imperative summaries with prefixes such as `feat:`, `fix:`, and `reports:`; follow that pattern and describe one logical change. Pull requests should explain the behavior or result, note relevant tests and evaluation commands, link related course issues when applicable, and include report/dashboard updates when outputs change. Include screenshots only when they help review a visual dashboard change.

## Security & Configuration Tips

Do not commit secrets or real personal data. Treat `instakill.db`, model files, and downloaded datasets as local/generated artifacts; verify whether an artifact is expected before adding or refreshing it. Keep database and dataset setup reproducible through the existing scripts.
