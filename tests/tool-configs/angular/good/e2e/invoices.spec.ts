import { expect, test } from '@playwright/test';

test('lists the outstanding invoices', async ({ page }) => {
  await page.goto('/');

  await expect(page.getByRole('listitem')).toHaveCount(1);
});
