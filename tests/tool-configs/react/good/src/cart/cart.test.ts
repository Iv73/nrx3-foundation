import { describe, expect, it } from 'vitest';

import type { CartItem } from './cart';
import {
  MAX_QUANTITY_PER_ITEM,
  MINIMUM_ORDER_CENTS,
  canCheckout,
  cartTotalCents,
  withQuantity,
} from './cart';

const MUG: CartItem = {
  sku: 'MUG',
  name: 'Mug',
  unitPriceCents: 1_200,
  quantity: 1,
};

describe('cartTotalCents', () => {
  it('multiplies each unit price by its quantity', () => {
    const quantity = 3;

    expect(cartTotalCents([{ ...MUG, quantity }])).toBe(3_600);
  });
});

describe('canCheckout', () => {
  it('refuses an empty cart', () => {
    expect(canCheckout([])).toBe(false);
  });

  it('refuses a cart under the minimum order', () => {
    expect(canCheckout([MUG])).toBe(false);
  });

  it('accepts a cart at the minimum order', () => {
    const item = { ...MUG, unitPriceCents: MINIMUM_ORDER_CENTS };

    expect(canCheckout([item])).toBe(true);
  });
});

describe('withQuantity', () => {
  it.each([
    { requested: 0, expected: 1 },
    { requested: 4, expected: 4 },
    { requested: 99, expected: MAX_QUANTITY_PER_ITEM },
  ])(
    'keeps a requested quantity of $requested at $expected',
    ({ requested, expected }) => {
      const [updated] = withQuantity([MUG], MUG.sku, requested);

      expect(updated?.quantity).toBe(expected);
    },
  );
});
