import { InvoiceStatus } from './invoice.js';

const DAYS_TO_PAY = 30;
/** Days after the due date before a reminder is sent. */
export const GRACE_DAYS = 5;
const MS_PER_DAY = 24 * 60 * 60 * 1000;

/** The date after which an issued invoice is overdue. */
export function dueDate(issuedOn: Date): Date {
  return new Date(issuedOn.getTime() + DAYS_TO_PAY * MS_PER_DAY);
}

/** Tells whether the customer must still pay the invoice. */
export function isAwaitingPayment(status: InvoiceStatus): boolean {
  switch (status) {
    case InvoiceStatus.ISSUED:
      return true;
    case InvoiceStatus.DRAFT:
    case InvoiceStatus.PAID:
      return false;
    default:
      throw new Error(
        `Unknown invoice status: ${String(status satisfies never)}`,
      );
  }
}
