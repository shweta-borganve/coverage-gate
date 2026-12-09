# Contributing

Contributions, bug reports, and feature suggestions are welcome.

Before opening a pull request:
1. Add or update tests for your changes.
2. Run `ruff check .`
3. Run `black --check .`
4. Run `isort --check-only src tests`
5. Run `pytest -q`
6. Run `git diff --check`

Keep changes focused and include a clear pull request description.
