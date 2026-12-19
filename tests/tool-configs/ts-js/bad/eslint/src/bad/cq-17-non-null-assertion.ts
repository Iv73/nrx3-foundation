// expect: @typescript-eslint/no-non-null-assertion
export function firstItem(items: readonly string[]): string {
  return items[0]!;
}
