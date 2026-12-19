import { describe, expect, it } from 'vitest';

import type { Invoice } from './invoice.js';
import { subtotalCents, totalCents } from './invoice-total.js';

const ISSUE_DATE = new Date('2026-01-15T00:00:00Z');
const CONSULTING_HOUR_CENTS = 10_000;
const HOURS = 2;

function invoiceWith(overrides: Partial<Invoice> = {}): Invoice {
  return {
    id: 'INV-1',
    issuedOn: ISSUE_DATE,
    lines: [
      {
        description: 'Consulting',
        unitPriceCents: CONSULTING_HOUR_CENTS,
        quantity: HOURS,
      },
    ],
    ...overrides,
  };
}

describe('subtotalCents', () => {
  it('sums the lines when the customer has no discount', () => {
    expect(subtotalCents(invoiceWith())).toBe(20_000);
  });

  it('applies the customer discount', () => {
    const discountPercent = 10;

    expect(subtotalCents(invoiceWith({ discountPercent }))).toBe(18_000);
  });

  it.each([
    { quantity: 0, expected: 0 },
    { quantity: 1, expected: 10_000 },
    { quantity: 3, expected: 30_000 },
  ])(
    'multiplies the unit price by a quantity of $quantity',
    ({ quantity, expected }) => {
      const lines = [
        {
          description: 'Consulting',
          unitPriceCents: CONSULTING_HOUR_CENTS,
          quantity,
        },
      ];

      expect(subtotalCents(invoiceWith({ lines }))).toBe(expected);
    },
  );
});

describe('totalCents', () => {
  it('adds the sales tax to the subtotal', () => {
    expect(totalCents(invoiceWith())).toBe(22_995);
  });
});
