import { describe, expect, it } from 'vitest';

import { InvoiceStatus } from './invoice.js';
import { dueDate, isAwaitingPayment } from './payment-terms.js';

describe('dueDate', () => {
  it('falls thirty days after the issue date', () => {
    const issuedOn = new Date('2026-01-15T00:00:00Z');

    expect(dueDate(issuedOn)).toStrictEqual(new Date('2026-02-14T00:00:00Z'));
  });
});

describe('isAwaitingPayment', () => {
  it.each([
    { status: InvoiceStatus.DRAFT, expected: false },
    { status: InvoiceStatus.ISSUED, expected: true },
    { status: InvoiceStatus.PAID, expected: false },
  ])('is $expected for a $status invoice', ({ status, expected }) => {
    expect(isAwaitingPayment(status)).toBe(expected);
  });

  it('finds no invoice awaiting payment among drafts and paid ones', () => {
    const statuses = [InvoiceStatus.DRAFT, InvoiceStatus.PAID];

    const awaiting =
      statuses.find((status) => isAwaitingPayment(status)) ?? null;

    expect(awaiting).toBeNull();
  });
});
