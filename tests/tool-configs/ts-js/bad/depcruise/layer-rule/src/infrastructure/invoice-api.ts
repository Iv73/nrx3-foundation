/** Reads an invoice from the server. */
export async function fetchInvoice(id: string): Promise<unknown> {
  const response = await fetch(`/api/invoices/${id}`);
  return response.json();
}
