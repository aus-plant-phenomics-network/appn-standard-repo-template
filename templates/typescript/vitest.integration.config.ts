import { defineConfig } from 'vitest/config';

// Integration tests cross a real boundary (a socket, a database) (§3.6). Run
// with `npm run test:integration`; CI runs them in their own job.
export default defineConfig({
  test: {
    environment: 'node',
    include: ['tests/integration/**/*.test.ts'],
    restoreMocks: true,
  },
});
