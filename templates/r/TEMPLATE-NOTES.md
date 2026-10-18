# R template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §5, plus the
universal requirements in §3.

## What is here

| File | Purpose |
|---|---|
| `DESCRIPTION` | Package metadata; `Imports:` is the dependency declaration (§5) |
| `NAMESPACE` | roxygen2-generated — regenerate with `make document`, never hand-edit |
| `.lintr` | **lintr** config, with the §5 hard rules (`setwd`, `attach`, `sapply`, `library` in package code) wired to `undesirable_function_linter` |
| `.Rprofile` | **styler** options, renv activation, and guardrails (`warn = 1`, partial-match warnings) |
| `Makefile` | `make check` runs exactly what CI runs (§3.11) |
| `.github/workflows/ci.yml` | Format check → lint → `R CMD check` across three platforms → coverage |
| `R/measurements.R` | roxygen2 docs, `\|>` pipe, `.data` pronoun, `stopifnot()` guards |
| `tests/testthat/` | testthat 3rd edition, sentence-style descriptions, float tolerances |

## First steps

```bash
# 1. Rename the package: DESCRIPTION Package:, NAMESPACE, tests/testthat.R
# 2. Set up the environment
Rscript -e 'install.packages("renv"); renv::init()'
Rscript -e 'renv::snapshot()'    # commit renv.lock (§3.8)

# 3. Verify
make check
```

## Formatting: styler

R has no config file for formatting — styler is configured through options, set
in `.Rprofile` so the RStudio addin, the command line and CI all agree.

```bash
make format         # rewrite files in place
make format-check   # CI mode: fail if anything would change
```

`styler::tidyverse_style(indent_by = 2)` is the tidyverse default and matches
`.editorconfig`. The `.lintr` config deliberately disables
`indentation_linter`, `trailing_whitespace_linter` and
`spaces_left_parentheses_linter` so the linter never argues with the formatter
(§2.5).

**If you prefer [Air](https://posit-dev.github.io/air/)** (Posit's newer, faster
R formatter): add an `air.toml` with `line-width = 88`, replace the `format`
targets in the `Makefile`, and delete `styler` from `Suggests:`. §5 names styler
as the standard, so raise the swap with the technical lead first.

## Analysis scripts vs packages

This template is a **package**, which §5 recommends over a long script: a
900-line analysis script is not maintainable, and packages get you testing,
documentation and dependency declaration for free.

For genuinely script-shaped work, keep the same tooling (`.lintr`, `.Rprofile`,
renv, the Makefile) and:

- put functions in `R/` and `source()` them from a thin driver script,
- use the `here` package for paths — never `setwd()` (§5),
- call `set.seed()` in the driver and record the value in the output,
- write `sessionInfo()` or `renv::snapshot()` output into the results directory
  for anything supporting a publication.

## What you still have to do

- [ ] Rename the package in `DESCRIPTION`, `NAMESPACE` and `tests/testthat.R`
- [ ] Fill in `Authors@R`, `Title` and `Description`
- [ ] `renv::init()` and commit `renv.lock`
- [ ] `make document` to generate `man/`
- [ ] *Optional:* add CI jobs to the branch protection rule as **required status checks** (blocks merges until CI passes)
