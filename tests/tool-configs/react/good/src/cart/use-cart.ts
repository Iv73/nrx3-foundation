import { useCallback, useState } from 'react';

import type { CartItem } from './cart';
import { withQuantity } from './cart';

export interface CartState {
  readonly items: readonly CartItem[];
  readonly changeQuantity: (sku: string, quantity: number) => void;
  readonly remove: (sku: string) => void;
}

/** The cart's items and the actions that change them. */
export function useCart(initialItems: readonly CartItem[]): CartState {
  const [items, setItems] = useState(initialItems);

  const changeQuantity = useCallback((sku: string, quantity: number) => {
    setItems((current) => withQuantity(current, sku, quantity));
  }, []);

  const remove = useCallback((sku: string) => {
    setItems((current) => current.filter((item) => item.sku !== sku));
  }, []);

  return { items, changeQuantity, remove };
}
