/**
 * End-to-end coverage of a critical user path (§3.6). Few of these, but they
 * must exist.
 *
 * Requires @playwright/test:  npm i -D @playwright/test && npx playwright install
 */
import { expect, test } from '@playwright/test';

test.describe('dataset search', () => {
  test('a researcher can find a dataset by reference code', async ({ page }) => {
    // Arrange
    await page.goto('/');

    // Act
    await page.getByRole('searchbox', { name: 'Search datasets' }).fill('APN-000123');
    await page.getByRole('button', { name: 'Search' }).click();

    // Assert
    await expect(page.getByRole('heading', { name: 'Glasshouse trial 4' })).toBeVisible();
  });

  // §7: accessibility is not optional for public-facing APPN portals.
  test('the search form is reachable and operable by keyboard', async ({ page }) => {
    await page.goto('/');

    await page.keyboard.press('Tab');
    await expect(page.getByRole('searchbox', { name: 'Search datasets' })).toBeFocused();
  });
});
