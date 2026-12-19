// expect: @typescript-eslint/no-unused-vars, @typescript-eslint/no-unused-private-class-members
export class Cart {
  private readonly forgotten = 'never read';

  public size(items: readonly string[]): number {
    const unused = items.at(0);
    return items.length;
  }
}
