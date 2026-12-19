// expect: @typescript-eslint/no-wrapper-object-types, @typescript-eslint/no-empty-object-type
export function describe(value: String, extra: {}): string {
  return `${value.toString()} ${JSON.stringify(extra)}`;
}
