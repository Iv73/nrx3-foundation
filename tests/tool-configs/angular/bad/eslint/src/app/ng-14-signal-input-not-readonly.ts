// expect: @angular-eslint/prefer-signals
import { ChangeDetectionStrategy, Component, input } from '@angular/core';

@Component({
  selector: 'app-greeting',
  template: '<p>Hello {{ name() }}</p>',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Greeting {
  public name = input('world');
}
