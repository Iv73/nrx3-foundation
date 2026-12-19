// expect: eqeqeq
export function isMissing(value: string | null): boolean {
  return value == null;
}
