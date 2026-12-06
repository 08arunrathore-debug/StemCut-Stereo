# Development

Follow the approved plan and phase gates. Preserve the existing license and
third-party provenance. See IMPLEMENTATION_STATUS.md before choosing a task.

Install uv from its official distribution, then run:

```bash
uv sync --locked --group dev
uv run --locked pytest --cov
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked python scripts/check_repository.py
```

The pinned Python is downloaded during explicit development setup if missing.
The application itself never provisions dependencies or models implicitly.
Use `uv lock --upgrade-package NAME` for reviewed dependency updates; review the
lock diff and audits, then test. Restore a previously committed lockfile to roll
back and run `uv sync --locked`. Do not discard unrelated working changes.

Current optional desktop/train groups are intentionally empty and not evidence
of a desktop/training environment. Tests use synthetic arrays for contracts and
inert bytes for hashes only; neither demonstrates real separation or quality.

The CI matrix is configured for Linux, Windows and macOS, but unexecuted CI is
not a passing platform result. Hooks are optional local quality helpers; CI is
authoritative. The shell-specific local hook paths may need platform adaptation.
