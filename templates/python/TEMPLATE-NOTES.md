# Python template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §4, plus the
universal requirements in §3.

## What is here

| File | Purpose |
|---|---|
| `pyproject.toml` | PEP 621 metadata, plus **Black**, **Ruff**, **mypy**, **pytest** and **coverage** configuration, each rule cross-referenced to the standard it enforces |
| `.python-version` | Pins the runtime (§3.8) |
| `Makefile` | `make check` runs exactly what CI runs (§3.11) |
| `.pre-commit-config.yaml` | Formatter, linter, type check and secret detection on commit |
| `.github/workflows/ci.yml` | lint → format check → type check → test → build → integration |
| `config/config.yaml` | Non-secret settings, loaded and validated by `config.py` — see *Configuration* below |
| `src/appn_example/` | Package laid out per §3.1, demonstrating the §4.2 conventions. `cli.py` is the entry point; `structured_logging.py` JSON logging; `phenotype.py` the scientific-code example |
| `tests/` | Mirrors `src/`; Arrange-Act-Assert, behaviour-describing names. `tests/integration/` runs the CLI against a real local HTTP server (`make test-integration`) |

## First steps

```bash
# 1. Rename the package everywhere
grep -rl appn_example . | xargs sed -i '' 's/appn_example/your_package/g'   # macOS
mv src/appn_example src/your_package

# 2. Choose your formatter — see below
# 3. Install and verify
make install
make check
```

## Choosing a formatter: Black or Ruff format

§4.1 allows either. **Pick one per repository** and delete the other, in three
places:

| | Keep Black | Keep Ruff format |
|---|---|---|
| `pyproject.toml` | `[tool.black]` | `[tool.ruff.format]` |
| `.pre-commit-config.yaml` | the `black` hook | the `ruff-format` hook |
| `Makefile` | `format-black` → rename to `format` | `format` |
| `.github/workflows/ci.yml` | `black --check .` | `ruff format --check .` |

They produce near-identical output — Ruff's formatter is a reimplementation of
Black's algorithm — so switching later costs one reformatting commit. Ruff is
faster and means one tool instead of two; Black is the long-standing default
and what most contributors will have installed already.

Whichever you pick, **line length must stay 88** in both config blocks (§3.13),
and the linter must not also police formatting: `E501` and the quote/indent
rules are already in Ruff's `ignore` list for exactly this reason.

## Configuration

Settings live in `config/config.yaml`, committed and **secret-free** (§3.9).
`config.py` loads it, applies environment overrides, and validates the result
with pydantic before anything else runs:

| Source | Example | Wins over |
|---|---|---|
| Environment | `APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS=60` | the file |
| File | `upstream.timeout_seconds: 30` | defaults in the model |

- Secrets come from the environment only. `upstream.api_token` is read from
  `APPN_EXAMPLE__UPSTREAM__API_TOKEN`; putting it in the file is a startup error.
- Unknown keys are errors, so a typo cannot be silently ignored.
- Error messages name the key but never echo the value, so a misplaced secret
  does not end up in a log.
- Use another file with `--config path` or `APPN_EXAMPLE_CONFIG=path`.

## Logging

`structured_logging.py` writes one JSON object per line to stderr, leaving
stdout for program output. Library modules just use
`logging.getLogger(__name__)`; anything in `extra=` becomes a JSON field, and
`log_context(run_id=...)` adds fields to every line in a block. Set
`app.log_format: "text"` for a readable single-line format during local
development.

Credential-like fields (`token`, `password`, `authorization`, ...) are
redacted, including inside nested dicts. That is a safety net, not a licence
(§3.7).

## Environment management

§4.1 prefers `uv`. The template uses plain `pip install -e ".[dev]"` so it works
everywhere; to switch:

```bash
uv sync --all-extras       # generates and maintains uv.lock
uv run pytest
```

Commit the lockfile whichever tool you use (§3.8).

## What you still have to do

- [ ] Rename the package and update `[project] name`
- [ ] Fill in `[project] description`, authors and URLs
- [ ] Pick a formatter and delete the other
- [ ] Replace `phenotype.py` with your own domain code, keeping a reference-value test and a validation test for it
- [ ] Rename the `APPN_EXAMPLE_` environment prefix in `config.py` to match the project
- [ ] Add service containers (e.g. Postgres) to the `integration` CI job when the project gains them
- [ ] Generate a `detect-secrets` baseline: `detect-secrets scan > .secrets.baseline`
- [ ] Enable the `pip` ecosystem in `.github/dependabot.yml`
- [ ] *Optional:* add CI jobs to the branch protection rule as **required status checks** (blocks merges until CI passes)
