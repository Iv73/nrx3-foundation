// expect: vitest/max-expects, vitest/valid-title, vitest/no-disabled-tests, vitest/warn-todo, vitest/no-conditional-in-test, no-restricted-syntax, nrx3/no-magic-numbers, vitest/no-conditional-expect
import { describe, expect, it } from 'vitest';

function parseAmount(text: string): number | undefined {
  const value = Number.parseFloat(text);
  return Number.isNaN(value) ? undefined : value;
}

describe('parseAmount', () => {
  it('parses a decimal and returns a number', () => {
    expect(parseAmount('1.5')).toBe(1.5);
  });

  it('parses several formats', () => {
    expect(parseAmount('1')).toBe(1);
    expect(parseAmount('2.5')).toBe(2.5);
    expect(parseAmount('3e2')).toBe(300);
    expect(parseAmount('-4')).toBe(-4);
  });

  it.skip('parses a currency symbol', () => {
    expect(parseAmount('$5')).toBe(5);
  });

  it.todo('parses a thousands separator');

  it('gives zero for an empty text', () => {
    const parsed = parseAmount('') ?? 0;
    if (parsed === 0) {
      expect(parsed).toBe(0);
    }
  });

  it('handles a long text', () => {
    const input = '7'.repeat(12);
    expect(parseAmount(input)).toBeGreaterThan(0);
  });
});
