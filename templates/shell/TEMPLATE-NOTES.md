# Shell template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §8.

## What is here

| File | Purpose |
|---|---|
| `.shellcheckrc` | **ShellCheck** config at `severity=style`, so warnings fail CI (§8) |
| `.editorconfig` | **shfmt** config — `-i 4 -ci` expressed as editorconfig keys, which shfmt reads natively |
| `scripts/sync-metadata.sh` | The §8 reference script, fleshed out: `set -euo pipefail`, usage, argument validation, `--dry-run` default on a destructive operation, `find -print0` |
| `tests/sync-metadata.bats` | **bats-core** suite covering usage, validation, the dry-run default and filenames with spaces |
| `Makefile` | `make check` runs exactly what CI runs (§3.11) |
| `.github/workflows/ci.yml` | Format check → lint → tests |

## First steps

```bash
make install      # shellcheck, shfmt, bats-core
make check
```

## shfmt is configured by .editorconfig, not by flags

§8 specifies `shfmt -i 4 -ci`. Rather than repeat those flags in the Makefile,
pre-commit hook and CI — three places to drift — they live in `.editorconfig`,
which shfmt reads automatically when invoked with no formatting flags:

| §8 flag | `.editorconfig` key |
|---|---|
| `-i 4` | `indent_size = 4` |
| `-ci` | `switch_case_indent = true` |
| `-bn` | `binary_next_line = true` |
| `-sr` | `space_redirects = true` |

Passing any formatting flag on the command line makes shfmt ignore the file
entirely, so keep `shfmt -w` / `shfmt -d` flag-free.

If your repository already has a root `.editorconfig` (the shared template ships
one), merge the `[*.{sh,bash,bats}]` block into it rather than keeping two files.

## When to stop writing shell

§8's size guide is ~100 lines. The example script is at about that limit, which
makes it a good illustration of the boundary: it is still glue — validate
arguments, count files, invoke `rclone`. The moment it needs to parse JSON
beyond a simple `jq` filter, do non-trivial arithmetic, or retry with backoff,
rewrite it in Python.

POSIX `sh` is a reasonable choice for minimal containers, but then **stay within
POSIX**: no `[[ ]]`, no arrays, no `local`. Writing Bash constructs under a
`#!/bin/sh` shebang is the failure that only shows up on the one host without
Bash (§8).

## What you still have to do

- [ ] Set `SHFMT_SHA256` in the CI workflow to the published checksum for the pinned release
- [ ] Replace the example script; keep the structure (`usage`, `log`, `die`, `parse_arguments`, `main "$@"`)
- [ ] *Optional:* add the check job to branch protection as a **required status check** (blocks merges until CI passes)
