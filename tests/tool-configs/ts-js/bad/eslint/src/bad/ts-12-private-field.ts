// expect: no-restricted-syntax, @typescript-eslint/prefer-readonly
export class Counter {
  #count = 0;
  private step = 1;

  public next(): number {
    this.#count += this.step;
    return this.#count;
  }
}
