export interface Invoice {
  readonly id: string;
  readonly customer: string;
  readonly amountCents: number;
  readonly paid: boolean;
}

/** Tells whether the customer still owes the invoice. */
export function isOutstanding(invoice: Invoice): boolean {
  return !invoice.paid && invoice.amountCents > 0;
}

/** Sum of the invoices still owed, in cents. */
export function outstandingCents(invoices: readonly Invoice[]): number {
  return invoices
    .filter(isOutstanding)
    .reduce((sum, invoice) => sum + invoice.amountCents, 0);
}
