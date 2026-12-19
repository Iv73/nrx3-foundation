/** A line of an invoice, in cents to avoid rounding errors. */
export interface InvoiceLine {
  readonly description: string;
  readonly unitPriceCents: number;
  readonly quantity: number;
}

export interface Invoice {
  readonly id: string;
  readonly issuedOn: Date;
  readonly lines: readonly InvoiceLine[];
  /** Absent when the customer has no negotiated discount. */
  readonly discountPercent?: number;
}

export enum InvoiceStatus {
  DRAFT = 'draft',
  ISSUED = 'issued',
  PAID = 'paid',
}
