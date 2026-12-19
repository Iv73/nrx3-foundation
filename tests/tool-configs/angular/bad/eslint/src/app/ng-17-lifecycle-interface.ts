// expect: @angular-eslint/use-lifecycle-interface
import { ChangeDetectionStrategy, Component, signal } from '@angular/core';

@Component({
  selector: 'app-clock',
  template: '<p>{{ started() }}</p>',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Clock {
  protected readonly started = signal(false);

  public ngOnInit(): void {
    this.started.set(true);
  }
}
