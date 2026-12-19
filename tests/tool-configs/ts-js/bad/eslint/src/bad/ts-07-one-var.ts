// expect: one-var
export function bounds(values: readonly number[]): readonly number[] {
  const low = Math.min(...values),
    high = Math.max(...values);
  return [low, high];
}
