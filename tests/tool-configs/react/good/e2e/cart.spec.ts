import { expect, test } from '@playwright/test';

test.describe('cart', () => {
  test('filters the items by name', async ({ page }) => {
    await page.goto('/');

    await page.getByLabel('Filter').fill('lamp');

    await expect(page.getByRole('listitem')).toHaveCount(1);
  });

  test('disables checkout for an empty cart', async ({ page }) => {
    await page.goto('/?cart=empty');

    await expect(page.getByRole('button', { name: 'Checkout' })).toBeDisabled();
  });
});
