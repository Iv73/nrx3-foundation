// expect: @angular-eslint/prefer-inject, @typescript-eslint/consistent-type-imports
import { Injectable } from '@angular/core';

import { InvoiceStore } from './invoices/invoice-store';

@Injectable({ providedIn: 'root' })
export class InvoiceReport {
  public constructor(private readonly store: InvoiceStore) {}

  public count(): number {
    return this.store.all().length;
  }
}
