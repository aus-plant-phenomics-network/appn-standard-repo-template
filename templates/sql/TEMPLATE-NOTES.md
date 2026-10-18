# SQL template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §6.

## What is here

| File | Purpose |
|---|---|
| `.sqlfluff` | **SQLFluff** config — keyword casing, alias rules, `SELECT *` detection, comma position, reserved-word policy, each cross-referenced to §6 |
| `.sqlfluffignore` | Generated migrations and dbt build output |
| `models/staging/` | `stg_<system>__<entity>` — renaming and casting only |
| `models/intermediate/` | `int_<entity>_<verb>` — the business logic |
| `models/marts/` | `fct_<process>` and `dim_<entity>` |
| `models/schema.yml` | Descriptions plus uniqueness/not-null/relationship assertions (§6) |
| `migrations/` | Flyway-style versioned, forward-only migrations, with self-describing constraint names |
| `.github/workflows/ci.yml` | Lint, then `dbt build` against an ephemeral Postgres |

## First steps

```bash
make install
sqlfluff lint models     # should be clean
```

**Set your dialect first.** `.sqlfluff` ships with `dialect = postgres`. Change
it to `snowflake`, `bigquery`, `duckdb` or whatever you actually run — the
dialect changes what parses, so a wrong dialect produces nonsense errors.

## Formatter and linter are the same tool here

```bash
sqlfluff lint models     # report
sqlfluff fix models      # auto-fix layout, casing, aliasing
sqlfluff format models   # formatting-only pass, no lint rules
```

`sqlfluff fix` rewrites files. Run it on a clean working tree so you can read
the diff before staging it.

## Templating

`templater = jinja` handles dbt's `{{ ref() }}` and `{{ source() }}` well enough
for linting. If you use dbt macros heavily, switch to `templater = dbt` and
uncomment the `[sqlfluff:templater:dbt]` block — that renders through dbt
itself, which is slower but correct for macro-generated SQL.

For plain `.sql` files with no templating, set `templater = raw`.

## Not covered by the linter

SQLFluff cannot check these, so they stay review items (§3.4):

- **Parameterised queries only** in application code. String-concatenated SQL is
  a blocking finding (§3.9).
- **No `DELETE`/`UPDATE` without a `WHERE`** — destructive statements need
  explicit review (§6).
- **Materialisation choice** — a view for cheap logic, incremental for expensive
  or large models, documented either way.
- **Staging models carry no business logic.** A `CASE` statement in a `stg_`
  model is a layering violation the linter will happily pass.

## What you still have to do

- [ ] Set the correct `dialect` in `.sqlfluff`
- [ ] Decide leading vs trailing commas and set `line_position` once, repo-wide
- [ ] Replace the example models with real ones; keep the naming pattern
- [ ] Add `profiles.yml` for the CI target (credentials from Actions secrets)
- [ ] *Optional:* add the lint and build jobs to branch protection as **required status checks** (blocks merges until CI passes)
