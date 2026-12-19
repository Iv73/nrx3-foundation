import { ChangeDetectionStrategy, Component } from '@angular/core';

import { InvoiceList } from './invoices/invoice-list';

@Component({
  selector: 'app-root',
  imports: [InvoiceList],
  template: '<app-invoice-list />',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class App {}
