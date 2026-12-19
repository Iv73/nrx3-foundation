import { describe, expect, it } from 'vitest';

import type { Invoice } from './invoice';
import { isOutstanding, outstandingCents } from './invoice';

const UNPAID: Invoice = {
  id: 'A-1',
  customer: 'Acme',
  amountCents: 5_000,
  paid: false,
};
const PAID: Invoice = { ...UNPAID, id: 'A-2', paid: true };

describe('isOutstanding', () => {
  it.each([
    { invoice: UNPAID, expected: true },
    { invoice: PAID, expected: false },
    { invoice: { ...UNPAID, amountCents: 0 }, expected: false },
  ])('is $expected for invoice $invoice.id', ({ invoice, expected }) => {
    expect(isOutstanding(invoice)).toBe(expected);
  });
});

describe('outstandingCents', () => {
  it('sums only the unpaid invoices', () => {
    expect(outstandingCents([UNPAID, PAID])).toBe(5_000);
  });
});
