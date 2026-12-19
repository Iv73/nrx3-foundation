import { Injectable, computed, signal } from '@angular/core';

import type { Invoice } from './invoice';
import { outstandingCents } from './invoice';

/** The invoices the user sees, and what they still owe. */
@Injectable({ providedIn: 'root' })
export class InvoiceStore {
  private readonly invoices = signal<readonly Invoice[]>([]);

  public readonly all = this.invoices.asReadonly();
  public readonly outstanding = computed(() =>
    outstandingCents(this.invoices()),
  );

  public replaceAll(invoices: readonly Invoice[]): void {
    this.invoices.set(invoices);
  }
}
