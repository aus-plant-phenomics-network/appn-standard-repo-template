# TypeScript / JavaScript template

Implements [APPN Coding Standards](../../APPN-Coding-Standards.md) §7, plus the
universal requirements in §3.

## What is here

| File | Purpose |
|---|---|
| `package.json` | Scripts, engines pin, dependencies. `npm run check` = what CI runs |
| `tsconfig.json` | `strict: true` plus the flags strict leaves out, each explained |
| `.prettierrc.json` | **Prettier** — the formatter (§7). 100 columns, single quotes, trailing commas |
| `.prettierignore` | Generated files Prettier must not touch |
| `eslint.config.js` | **ESLint** flat config with `typescript-eslint`, type-aware, rules cross-referenced to the standard |
| `vitest.config.ts` | **Vitest** with an 80% coverage threshold (§3.6) |
| `.nvmrc` | Pins the runtime (§3.8) |
| `src/` | kebab-case modules, Zod boundary validation, named exports |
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

## Package manager

One per repository (§7). This template assumes **npm** (`npm ci` in CI, lockfile
committed). To use pnpm or yarn instead, change `packageManager` in
`package.json`, the `cache:` value in `.github/workflows/ci.yml`, and the
install command everywhere. Do not leave two lockfiles in the repository.

## What you still have to do

- [ ] Rename the package in `package.json` and update the repository URL
- [ ] Delete the `e2e` CI job and `tests/e2e/` if there is no browser surface
- [ ] Add `@playwright/test` to devDependencies if you keep the e2e job
- [ ] For a front-end project, add the framework's ESLint plugin (`eslint-plugin-react-hooks`, `eslint-plugin-jsx-a11y`) — accessibility is not optional (§7)
- [ ] Enable the `npm` ecosystem in `.github/dependabot.yml`
- [ ] Add CI jobs to the branch protection rule as **required status checks**
