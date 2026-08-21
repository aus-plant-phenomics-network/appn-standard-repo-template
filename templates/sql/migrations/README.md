# Migrations

Versioned, forward-only, and checked into the repository (§6).

## Rules

- **Reversible in principle.** Write the rollback statement in the PR
  description even when you do not ship a down-migration. "How do we back this
  out?" must have an answer before merge (§3.4).
- **Tested on production-shaped data** before release — row counts and index
  sizes change what is safe (§6).
- **No `DELETE` or `UPDATE` without a `WHERE`**, and any destructive statement
  needs explicit review (§6).
- **Additive first.** Add a column, backfill, switch reads, then drop the old
  column in a later release. A single migration that renames a column in place
  takes the application down with it.
- Long-running index builds use `CREATE INDEX CONCURRENTLY` outside a
  transaction on Postgres — note it in the PR, because it cannot be batched with
  the rest of the migration.

## Tooling

This template shows **Flyway** naming (`V001__description.sql`). For Python
projects, **Alembic** is the usual choice:

```bash
alembic revision -m "create measurement table"     # then edit the generated file
alembic upgrade head
```

Alembic's generated files live in `migrations/versions/` and are excluded from
SQLFluff and the formatters — leave them as the generator wrote them.

Whichever tool you use, the version sequence is linear. Two developers creating
migrations on separate branches must resolve the ordering before merge, not
after.
