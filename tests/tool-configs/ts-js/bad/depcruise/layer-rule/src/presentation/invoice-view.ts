import { fetchInvoice } from '../infrastructure/invoice-api.js';

/** Renders an invoice as text. */
export async function renderInvoice(id: string): Promise<string> {
  return JSON.stringify(await fetchInvoice(id));
}
