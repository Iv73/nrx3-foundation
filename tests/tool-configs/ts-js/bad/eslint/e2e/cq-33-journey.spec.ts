// expect: playwright/max-expects, playwright/valid-title, playwright/no-skipped-test, playwright/no-wait-for-timeout
import { expect, test } from '@playwright/test';

const SETTLE_MS = 500;

test('opens the invoice and shows its total', async ({ page }) => {
  await page.goto('/invoices/INV-1');
  await page.waitForTimeout(SETTLE_MS);
  await expect(page.getByRole('heading')).toBeVisible();
  await expect(page.getByText('Customer')).toBeVisible();
  await expect(page.getByText('Lines')).toBeVisible();
  await expect(page.getByText('Tax')).toBeVisible();
  await expect(page.getByText('Total')).toBeVisible();
  await expect(page.getByText('Due')).toBeVisible();
});

test.skip('prints the invoice', async ({ page }) => {
  await page.goto('/invoices/INV-1/print');
  await expect(page.getByRole('heading')).toBeVisible();
});
