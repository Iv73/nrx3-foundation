import {
  ChangeDetectionStrategy,
  Component,
  inject,
  input,
  output,
} from '@angular/core';
import type { OnInit } from '@angular/core';

import type { Invoice } from './invoice';
import { isOutstanding } from './invoice';
import { InvoiceStore } from './invoice-store';

const CENTS_PER_DOLLAR = 100;
/** Shown until the invoice service is connected. */
const SAMPLE_INVOICES: readonly Invoice[] = [
  { id: 'A-1', customer: 'Acme', amountCents: 12_500, paid: false },
];

@Component({
  selector: 'app-invoice-list',
  templateUrl: './invoice-list.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class InvoiceList implements OnInit {
  private readonly store = inject(InvoiceStore);

  public readonly title = input('Invoices');
  public readonly invoiceOpened = output<Invoice>();

  protected readonly invoices = this.store.all;
  protected readonly outstandingDollars = (): number =>
    this.store.outstanding() / CENTS_PER_DOLLAR;

  public ngOnInit(): void {
    this.loadSample();
  }

  protected isOutstanding(invoice: Invoice): boolean {
    return isOutstanding(invoice);
  }

  protected openInvoice(invoice: Invoice): void {
    this.invoiceOpened.emit(invoice);
  }

  private loadSample(): void {
    this.store.replaceAll(SAMPLE_INVOICES);
  }
}
