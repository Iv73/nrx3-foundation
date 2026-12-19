import { act, renderHook } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import type { CartItem } from './cart';
import { useCart } from './use-cart';

const BOOK: CartItem = {
  sku: 'BOOK',
  name: 'Book',
  unitPriceCents: 3_000,
  quantity: 1,
};

describe('useCart', () => {
  it('removes an item', () => {
    const { result } = renderHook(() => useCart([BOOK]));

    act(() => {
      result.current.remove(BOOK.sku);
    });

    expect(result.current.items).toStrictEqual([]);
  });

  it('changes the quantity of an item', () => {
    const quantity = 2;
    const { result } = renderHook(() => useCart([BOOK]));

    act(() => {
      result.current.changeQuantity(BOOK.sku, quantity);
    });

    expect(result.current.items[0]?.quantity).toBe(quantity);
  });
});
