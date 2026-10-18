# APPN starter templates

Working starting points for new repositories, implementing the
[APPN Coding Standards](../APPN-Coding-Standards.md). Every config file here
cross-references the section it enforces, so when a check fires you can find out
why the rule exists.

## Layout

```
templates/
├── shared/            Files every repository needs, whatever the language (§3.1)
├── python/            §4  — Black / Ruff, mypy, pytest
├── typescript/        §7  — Prettier, ESLint, Vitest, Playwright
├── r/                 §5  — styler, lintr, testthat, renv
├── sql/               §6  — SQLFluff, layered models, migrations
├── shell/             §8  — ShellCheck, shfmt, bats-core
└── other-languages/   §10 — Go, Rust, Java, C# starting points
```

A new repository is **`shared/` plus one language overlay**. The language
directories hold only what is language-specific, so there is one copy of the PR
template, one CODEOWNERS, one `.editorconfig` — and no drift between them.

## Use it

```bash
# Preview what would be created (default: nothing is written)
../scripts/new-repo.sh python /path/to/appn-new-thing

# Create it
../scripts/new-repo.sh --apply python /path/to/appn-new-thing appn-new-thing
```

The script copies `shared/`, overlays the language directory, concatenates the
two `.gitignore` files, substitutes `{{REPO_NAME}}`, and lists the placeholders
you still have to fill in. Languages: `python`, `typescript`, `r`, `sql`,
`shell`, or `none` for the shared files alone.

Doing it by hand is two `cp` commands and a `cat` — the script exists so nobody
forgets the `.gitignore` merge.

## Testing the templates themselves

`../scripts/selftest.sh python` (or `typescript`) scaffolds a fresh repository
into a temporary directory and runs its own checks: lint, format, type check,
unit tests, integration tests, and for TypeScript the build. The
`Template self-test` workflow runs both on every pull request that touches
`templates/` or `scripts/`, so a template change that would break new
repositories is caught before anyone copies it.

The Python and TypeScript templates share one convention for configuration
(`config/config.yaml` plus `APPN_EXAMPLE__SECTION__KEY` environment overrides,
secrets from the environment only) and for logs (JSON lines on stderr with the
same field names). See each `TEMPLATE-NOTES.md`.

## Formatter and linter configs at a glance

Formatting is enforced by tooling, not by humans in review (§2.5, §3.4).

| Language | Formatter | Config lives in | Linter | Config lives in |
|---|---|---|---|---|
| Python | **Black** *or* Ruff format | `python/pyproject.toml` → `[tool.black]` / `[tool.ruff.format]` | Ruff | `python/pyproject.toml` → `[tool.ruff.lint]` |
| Python types | — | — | mypy (strict optional) | `python/pyproject.toml` → `[tool.mypy]` |
| TypeScript | Prettier | `typescript/.prettierrc.json` | ESLint + typescript-eslint | `typescript/eslint.config.js` |
| R | styler | `r/.Rprofile` (styler has no config file) | lintr | `r/.lintr` |
| SQL | SQLFluff | `sql/.sqlfluff` | SQLFluff (same tool) | `sql/.sqlfluff` |
| Shell | shfmt | `shell/.editorconfig` (shfmt reads it natively) | ShellCheck | `shell/.shellcheckrc` |
| Go | gofmt / goimports | (no config — that is the point) | golangci-lint | `other-languages/.golangci.yml` |
| Rust | rustfmt | `other-languages/rustfmt.toml` | Clippy | `other-languages/clippy.toml` |
| All | — | `shared/.editorconfig` (encoding, EOL, indent) | — | — |

**Line length is 88–100 (§3.13)** and must match everywhere it is declared —
formatter config, `.editorconfig`, and any linter that mentions it. Change them
together or not at all.

### Black or Ruff format?

§4.1 allows either. **Pick one per repository**, then delete the other from
`pyproject.toml`, `.pre-commit-config.yaml`, the `Makefile` and `ci.yml`.
Running both is a merge-conflict generator. They produce near-identical output —
Ruff's formatter reimplements Black's algorithm — so switching later costs one
reformatting commit. See `python/TEMPLATE-NOTES.md` for the exact four places.

## Pinning GitHub Actions

§3.11 requires actions pinned to a **full commit SHA**, not a tag: tags are
mutable, and a compromised action tag compromises every repository using it.

The workflows here pin `actions/checkout` and `actions/setup-python` to the SHAs
given in the standards document. Actions the guide does not cover are left at a
tag with a `# TODO(pin)` comment — a fabricated SHA would be worse than an
honest marker. Resolve them before the repository goes live:

```bash
# One action
gh api repos/actions/setup-node/git/ref/tags/v4.1.0 --jq .object.sha

# Or pin every action in every workflow at once
pipx install pinact && pinact run
```

Dependabot keeps SHA pins updated once `github-actions` is enabled in
`.github/dependabot.yml` — it rewrites the SHA and the version comment together.

## What the templates deliberately do not decide

- **Licence** — Apache-2.0 or MIT, confirmed with the project lead (§3.10).
  Both texts are in `shared/licenses/`; copy one to `LICENSE`.
- **Package manager** — one per repository, lockfile committed (§3.8).
- **Docstring convention** — Google or NumPy, one per repository (§4.1).
- **Leading or trailing commas in SQL** — consistent within a repository (§6).

## Keeping these current

These templates are downstream of `APPN-Coding-Standards.md`. When the standard
changes, the templates change in the same pull request — a template that
contradicts the guide is worse than no template, because it gets copied.
