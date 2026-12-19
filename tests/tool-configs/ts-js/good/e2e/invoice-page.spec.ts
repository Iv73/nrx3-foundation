import { expect, test } from '@playwright/test';

test.describe('invoice page', () => {
  test('shows the total with tax', async ({ page }) => {
    await page.goto('/invoices/INV-1');

    await expect(
      page.getByRole('heading', { name: 'Invoice INV-1' }),
    ).toBeVisible();
    await expect(page.getByTestId('invoice-total')).toHaveText('229.95 $');
  });

  test('marks an issued invoice as awaiting payment', async ({ page }) => {
    await page.goto('/invoices/INV-1');

    await expect(page.getByText('Awaiting payment')).toBeVisible();
  });
});
