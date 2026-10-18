import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'node',
    // §7: unit tests sit beside the file they cover, as <name>.test.ts.
    // Integration tests live in tests/integration — see vitest.integration.config.ts.
    include: ['src/**/*.test.ts'],
    // Playwright owns tests/e2e (§3.6).
    exclude: ['node_modules', 'dist', 'tests/e2e'],
    restoreMocks: true,
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'lcov'],
      include: ['src/**/*.ts'],
      exclude: ['src/**/*.test.ts', 'src/index.ts'],
      // §3.6: target ≥80% on library and pipeline code. Reported, not enforced;
      // uncomment to fail the run below the target.
      // thresholds: {
      //   lines: 80,
      //   functions: 80,
      //   branches: 75,
      //   statements: 80,
      // },
    },
  },
});
