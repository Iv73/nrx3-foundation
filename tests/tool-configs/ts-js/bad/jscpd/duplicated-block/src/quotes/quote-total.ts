import type { Invoice, InvoiceLine } from '../invoicing/invoice.js';

const PERCENT = 100;
/** Sales tax of the province, as a rate. */
const SALES_TAX_RATE = 0.14975;

function lineTotalCents(line: InvoiceLine): number {
  return line.unitPriceCents * line.quantity;
}

/** Total before tax, after the customer's discount, in cents. */
export function subtotalCents(invoice: Invoice): number {
  const gross = invoice.lines.reduce(
    (sum, line) => sum + lineTotalCents(line),
    0,
  );
  // No discount is the normal case for most customers.
  const discountPercent = invoice.discountPercent ?? 0;
  return Math.round(gross * (1 - discountPercent / PERCENT));
}

/** Total of a quote with tax, in cents: the quote is priced like the invoice it becomes. */
export function quoteTotalCents(quote: Invoice): number {
  const subtotal = subtotalCents(quote);
  return subtotal + Math.round(subtotal * SALES_TAX_RATE);
}
