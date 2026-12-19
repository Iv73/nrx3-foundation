// expect: @angular-eslint/component-selector
import { ChangeDetectionStrategy, Component } from '@angular/core';

@Component({
  selector: 'invoice-badge',
  template: '<span>Invoice</span>',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class InvoiceBadge {}
