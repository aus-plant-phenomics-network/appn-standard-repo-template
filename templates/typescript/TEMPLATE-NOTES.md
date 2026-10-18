# TypeScript / JavaScript template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §7, plus the
universal requirements in §3.

## What is here

| File | Purpose |
|---|---|
| `package.json` | Scripts, engines pin, dependencies. `npm run check` = what CI runs |
| `package-lock.json` | Committed lockfile, so `npm ci` works in CI from the first push (§3.8) |
| `tsconfig.json` | `strict: true` plus the flags strict leaves out, each explained. Type-checks source, tests and tool configs |
| `tsconfig.build.json` | What `npm run build` compiles: `src/` only, no tests |
| `.prettierrc.json` | **Prettier** — the formatter (§7). 100 columns, single quotes, trailing commas |
| `.prettierignore` | Generated files Prettier must not touch |
| `eslint.config.js` | **ESLint** flat config with `typescript-eslint`, type-aware, rules cross-referenced to the standard |
| `vitest.config.ts` | **Vitest** unit tests with coverage reporting; the 80% threshold (§3.6) is there to uncomment |
| `vitest.integration.config.ts` | Integration tests in `tests/integration/` (`npm run test:integration`) |
| `config/config.yaml` | Non-secret settings, loaded and validated by `src/config.ts` — see *Configuration* below |
| `.nvmrc` | Pins the runtime (§3.8) |
| `src/` | kebab-case modules, Zod boundary validation, named exports. `cli.ts` is the entry point; `logger.ts` JSON logging; `phenotype.ts` the scientific-code example |
| `tests/e2e/` | Playwright, for the few paths that must be covered end to end |

## First steps

```bash
npm install
npm run check
```

## Formatter and linter: who owns what

Prettier owns formatting. ESLint owns correctness. They must not overlap:

- `eslint-config-prettier` is applied **last** in `eslint.config.js` and switches
  off every ESLint rule that would fight the formatter.
- No `printWidth` argument in ESLint, no `max-len` rule. Line length lives in
  `.prettierrc.json` only.
- If you find yourself adding an ESLint rule about whitespace, quotes or commas,
  stop — Prettier already decided.

Prettier's `printWidth` is 100 here, matching the 88–100 band in §3.13 and the
`.editorconfig` in the shared template. Change both together or neither.

## Type-aware linting is on

`strictTypeChecked` and `stylisticTypeChecked` require type information, which
makes `npm run lint` slower than a syntax-only run. It is worth it: floating
promises, unsafe `any` propagation and misused promises are exactly the bugs
that reach production otherwise. If lint time becomes a problem, cache it in CI
rather than dropping the type-aware configs.

## Configuration

Settings live in `config/config.yaml`, committed and **secret-free** (§3.9).
`src/config.ts` loads it, applies environment overrides, and validates the
result with Zod before anything else runs:

| Source | Example | Wins over |
|---|---|---|
| Environment | `APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS=60` | the file |
| File | `upstream.timeout_seconds: 30` | defaults in the schema |

- Secrets come from the environment only. `upstream.api_token` is read from
  `APPN_EXAMPLE__UPSTREAM__API_TOKEN`; putting it in the file is a startup error.
- Unknown keys are errors, so a typo cannot be silently ignored.
- Use another file with `--config path` or `APPN_EXAMPLE_CONFIG=path`.

The shape is identical to the Python template's, so a team running both reads
one convention.

## Logging

`src/logger.ts` wraps **pino** and writes one JSON object per line to stderr,
leaving stdout for program output. The field names (`timestamp`, `level`,
`logger`, `message`, `run_id`, snake_case extras) match the Python template, so
logs from both languages query the same way. Set `app.log_format: "text"` for a
readable single-line format during local development.

Credential-like fields (`token`, `password`, `authorization`, ...) are redacted
by pino, up to one level deep. That is a safety net, not a licence (§3.7).

## Package manager

One per repository (§7). This template assumes **npm** (`npm ci` in CI, lockfile
committed). To use pnpm or yarn instead, change `packageManager` in
`package.json`, the `cache:` value in `.github/workflows/ci.yml`, and the
install command everywhere. Do not leave two lockfiles in the repository.

## What you still have to do

- [ ] Rename the package in `package.json` and update the repository URL
- [ ] Delete the `e2e` CI job and `tests/e2e/` if there is no browser surface
- [ ] If you keep the e2e job: `npm i -D @playwright/test`, add a `playwright.config.ts` (the CI job runs once that file exists), and remove `tests/e2e` from the `tsconfig.json` exclude list and the ESLint ignores
- [ ] Rename the `APPN_EXAMPLE_` environment prefix in `src/config.ts` to match the project
- [ ] For a front-end project, add the framework's ESLint plugin (`eslint-plugin-react-hooks`, `eslint-plugin-jsx-a11y`) — accessibility is not optional (§7)
- [ ] Enable the `npm` ecosystem in `.github/dependabot.yml`
- [ ] *Optional:* add CI jobs to the branch protection rule as **required status checks** (blocks merges until CI passes)
