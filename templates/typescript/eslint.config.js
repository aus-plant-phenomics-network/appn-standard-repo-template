// ESLint flat config — §7: ESLint with typescript-eslint.
//
// Formatting rules are deliberately absent: Prettier owns formatting, and
// eslint-config-prettier (applied last) switches off anything that would
// conflict. Reviewers do not comment on formatting either (§3.4).
import js from '@eslint/js';
import { defineConfig } from 'eslint/config';
import tseslint from 'typescript-eslint';
import prettier from 'eslint-config-prettier';

export default defineConfig(
  {
    // tests/e2e is linted once @playwright/test is installed: remove it from here
    // and from the tsconfig.json exclude list together.
    ignores: ['dist/**', 'coverage/**', 'node_modules/**', 'playwright-report/**', 'tests/e2e/**'],
  },

  js.configs.recommended,

  // Type-aware linting. Slower than the syntactic rules, and worth it: this is
  // what catches floating promises and unsafe `any` flowing through the code.
  ...tseslint.configs.strictTypeChecked,
  ...tseslint.configs.stylisticTypeChecked,

  {
    languageOptions: {
      parserOptions: {
        // This file is plain JS outside tsconfig.json; everything else is in it.
        projectService: { allowDefaultProject: ['eslint.config.js'] },
        tsconfigRootDir: import.meta.dirname,
      },
    },
    rules: {
      // --- §7: No `any` ---------------------------------------------------
      '@typescript-eslint/no-explicit-any': 'error',
      // Escape hatches need an inline comment justifying them (§7).
      '@typescript-eslint/ban-ts-comment': [
        'error',
        { 'ts-expect-error': 'allow-with-description', minimumDescriptionLength: 10 },
      ],

      // --- §7: async/await, handled rejections -----------------------------
      '@typescript-eslint/no-floating-promises': 'error',
      '@typescript-eslint/no-misused-promises': 'error',
      '@typescript-eslint/await-thenable': 'error',
      '@typescript-eslint/return-await': ['error', 'in-try-catch'],

      // --- §7: strict equality, ?? and ?. over truthiness ------------------
      eqeqeq: ['error', 'always', { null: 'ignore' }],
      '@typescript-eslint/prefer-nullish-coalescing': 'error',
      '@typescript-eslint/prefer-optional-chain': 'error',
      '@typescript-eslint/strict-boolean-expressions': [
        'error',
        { allowString: false, allowNumber: false, allowNullableObject: true },
      ],

      // --- §7: const by default, never var; named exports ------------------
      'no-var': 'error',
      'prefer-const': 'error',
      'no-restricted-syntax': [
        'error',
        {
          selector: 'ExportDefaultDeclaration',
          message:
            'Use named exports (§7) — they refactor and autocomplete better. Framework files that require a default export may disable this rule with a justification.',
        },
      ],

      // --- §3.13: no dead code, no unreferenced TODOs ----------------------
      '@typescript-eslint/no-unused-vars': [
        'error',
        { argsIgnorePattern: '^_', varsIgnorePattern: '^_' },
      ],
      'no-warning-comments': ['warn', { terms: ['todo', 'fixme'], location: 'start' }],

      // --- §3.7: print() is not logging; console is not logging either -----
      'no-console': ['error', { allow: ['warn', 'error'] }],

      // --- §3.12: naming ---------------------------------------------------
      '@typescript-eslint/naming-convention': [
        'error',
        { selector: 'default', format: ['camelCase'] },
        { selector: 'variable', format: ['camelCase', 'UPPER_CASE', 'PascalCase'] },
        { selector: 'parameter', format: ['camelCase'], leadingUnderscore: 'allow' },
        { selector: 'typeLike', format: ['PascalCase'] },
        // No `I` prefix on interfaces, no `T` prefix on types (§7).
        {
          selector: 'interface',
          format: ['PascalCase'],
          custom: { regex: '^I[A-Z]', match: false },
        },
        { selector: 'enumMember', format: ['UPPER_CASE'] },
        // Object literal keys are often external contracts (API fields, HTTP
        // headers) and are not ours to rename.
        { selector: 'objectLiteralProperty', format: null },
      ],
    },
  },

  // Tests: relax the rules that only make sense in production code.
  {
    files: ['**/*.test.ts', '**/*.spec.ts', 'tests/**/*.ts', '*.config.ts'],
    rules: {
      '@typescript-eslint/no-non-null-assertion': 'off',
      '@typescript-eslint/no-unsafe-assignment': 'off',
      'no-console': 'off',
    },
  },

  // Tool config files: ESLint, Vitest and friends load the default export.
  {
    files: ['*.config.js', '*.config.ts'],
    rules: { 'no-restricted-syntax': 'off' },
  },

  // Must come last — turns off every rule Prettier already handles.
  prettier,
);
