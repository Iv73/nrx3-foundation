// expect: @typescript-eslint/no-useless-constructor
export class Greeter {
  public constructor() {}

  public greet(): string {
    return 'hello';
  }
}
