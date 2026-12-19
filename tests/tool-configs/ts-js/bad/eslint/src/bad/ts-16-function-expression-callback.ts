// expect: prefer-arrow-callback
export function doubled(values: readonly number[]): number[] {
  return values.map(function (value) {
    return value + value;
  });
}
