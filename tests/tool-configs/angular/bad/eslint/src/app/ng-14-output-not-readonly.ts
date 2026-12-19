// expect: @angular-eslint/prefer-output-readonly
import {
  ChangeDetectionStrategy,
  Component,
  EventEmitter,
  Output,
} from '@angular/core';

@Component({
  selector: 'app-save-button',
  template: '<button type="button" (click)="save()">Save</button>',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class SaveButton {
  @Output() public saved = new EventEmitter<void>();

  protected save(): void {
    this.saved.emit();
  }
}
