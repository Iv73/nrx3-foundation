// expect: @angular-eslint/component-selector
import { ChangeDetectionStrategy, Component, output } from '@angular/core';

@Component({
  selector: 'promo-banner',
  templateUrl: './promo-banner.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PromoBanner {
  public readonly closed = output();
}
