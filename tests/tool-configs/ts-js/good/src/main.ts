import { InvoiceStatus } from './invoicing/invoice.js';
import { totalCents } from './invoicing/invoice-total.js';
import { dueDate, isAwaitingPayment } from './invoicing/payment-terms.js';
import { Retrier } from './shared/retry.js';

const RETRY_POLICY = { attempts: 3, delayMs: 200 };
const CENTS_PER_DOLLAR = 100;
const DOLLAR_DECIMALS = 2;

function sleep(milliseconds: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, milliseconds);
  });
}

function serviceError(problem: string): Error {
  return new Error(`Invoice service: ${problem}`);
}

async function loadInvoiceId(): Promise<string> {
  const response = await fetch('/api/invoices/latest');
  if (response.status === 404) {
    throw serviceError('no invoice yet');
  }
  if (!response.ok) {
    throw serviceError(`answered ${String(response.status)}`);
  }
  const body: unknown = await response.json();
  if (
    typeof body !== 'object' ||
    body === null ||
    !('id' in body) ||
    typeof body.id !== 'string'
  ) {
    throw serviceError('sent an invoice without an id');
  }
  return body.id;
}

async function main(): Promise<void> {
  const id = await new Retrier(RETRY_POLICY, sleep).run(loadInvoiceId);
  const issuedOn = new Date();
  const invoice = { id, issuedOn, lines: [] };
  const total = totalCents(invoice) / CENTS_PER_DOLLAR;
  console.info(
    `Invoice ${id}: ${total.toFixed(DOLLAR_DECIMALS)} $ due ${dueDate(issuedOn).toISOString()}`,
  );
  console.info(
    `Awaiting payment: ${String(isAwaitingPayment(InvoiceStatus.ISSUED))}`,
  );
}

await main();
