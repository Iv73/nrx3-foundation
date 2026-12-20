// expect: no-restricted-syntax
import { describe, expect, it } from 'vitest';

function findLabel(
  labels: Map<string, string>,
  key: string,
): string | undefined {
  return labels.get(key);
}

describe('findLabel', () => {
  it('finds the label of a known key', () => {
    const label = findLabel(new Map([['a', 'Alpha']]), 'a') ?? 'unknown';

    expect(label).toBe('Alpha');
  });
});
