// expect: no-restricted-syntax
export class IdGenerator {
  private static last = 0;

  public readonly id = IdGenerator.next();

  public static next(): number {
    this.last += 1;
    return this.last;
  }
}
