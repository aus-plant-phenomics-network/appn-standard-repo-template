# APPN repository template

The [APPN Coding Standards](APPN-Coding-Standards.md), plus working starter
repositories that implement them.

| | |
|---|---|
| [`APPN-Coding-Standards.md`](APPN-Coding-Standards.md) | The standard. Normative — *must* blocks a merge, *should* needs a stated reason. |
| [`templates/`](templates/) | Starting points for new repositories, per language. |
| [`scripts/new-repo.sh`](scripts/new-repo.sh) | Scaffolds a new repository from those templates. |

## Start a new repository

```bash
# Preview (nothing is written by default)
./scripts/new-repo.sh python /path/to/appn-new-thing

# Create it
./scripts/new-repo.sh --apply python /path/to/appn-new-thing appn-new-thing
```

Languages: `python`, `typescript`, `r`, `sql`, `shell`, or `none` for the
language-agnostic files alone. Each new repository is `templates/shared/` plus
one language overlay.

Then:

1. `git init && git branch -M main`
2. Copy a licence: `cp licenses/LICENSE-Apache-2.0 LICENSE && rm -r licenses`
3. Fill in the `{{PLACEHOLDER}}` markers — `grep -rnF '{{' .` finds them
4. Enable your ecosystem in `.github/dependabot.yml`
5. Run `make check` (or `npm run check`) before the first commit
6. Add the CI jobs to branch protection as **required status checks**

Each language directory has a `TEMPLATE-NOTES.md` covering the decisions you
still have to make and what to delete.

## What the templates cover

| Language | Standard | Formatter | Linter | Tests |
|---|---|---|---|---|
| Python | §4 | Black *or* Ruff format | Ruff, mypy | pytest |
| TypeScript / JS | §7 | Prettier | ESLint + typescript-eslint | Vitest, Playwright |
| R | §5 | styler | lintr | testthat |
| SQL | §6 | SQLFluff | SQLFluff | dbt assertions |
| Shell | §8 | shfmt | ShellCheck | bats-core |
| Go, Rust, Java, C# | §10 | community standard | golangci-lint, Clippy, … | — |

Every repository also gets the §3.1 mandatory files (README, LICENSE,
CONTRIBUTING, CHANGELOG, CITATION.cff, SECURITY.md), the `.github/` metadata
(CODEOWNERS, Dependabot, PR and issue templates), CodeQL and release workflows,
ADR and runbook templates, and a `.gitignore` that excludes secrets and research
data.

See [`templates/README.md`](templates/README.md) for the full config index and
the note on pinning GitHub Actions to commit SHAs.

## Changing the standard

Raise a pull request against `APPN-Coding-Standards.md` with the rationale in
the description (§12). **Update the templates in the same pull request** — a
template that contradicts the guide is worse than no template, because it gets
copied into every new repository before anyone notices.
