import { useMemo, useState } from 'react';
import type { ReactElement } from 'react';

import { useDebouncedValue } from '../shared/use-debounced-value';
import type { CartItem } from './cart';
import { canCheckout, cartTotalCents } from './cart';
import { useCart } from './use-cart';

const CENTS_PER_DOLLAR = 100;
const PRICE_DECIMALS = 2;
const FILTER_DELAY_MS = 300;

export interface CartSummaryProps {
  readonly initialItems: readonly CartItem[];
  readonly onCheckout: (items: readonly CartItem[]) => Promise<void>;
}

function formatPrice(cents: number): string {
  return `${(cents / CENTS_PER_DOLLAR).toFixed(PRICE_DECIMALS)} $`;
}

/** The cart with a filter, each item's quantity and the checkout button. */
export function CartSummary({
  initialItems,
  onCheckout,
}: CartSummaryProps): ReactElement {
  const { items, changeQuantity, remove } = useCart(initialItems);
  const [filter, setFilter] = useState('');
  const [error, setError] = useState<string | null>(null);
  const debouncedFilter = useDebouncedValue(filter, FILTER_DELAY_MS);

  const visibleItems = useMemo(
    () =>
      items.filter((item) =>
        item.name.toLowerCase().includes(debouncedFilter.toLowerCase()),
      ),
    [items, debouncedFilter],
  );

  async function checkout(): Promise<void> {
    try {
      await onCheckout(items);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Checkout failed');
    }
  }

  return (
    <section aria-label="Cart">
      <input
        aria-label="Filter"
        value={filter}
        onChange={(event) => {
          setFilter(event.target.value);
        }}
      />
      <ul>
        {visibleItems.map((item) => (
          <li key={item.sku}>
            <span>{item.name}</span>
            <input
              type="number"
              aria-label={`Quantity of ${item.name}`}
              value={item.quantity}
              onChange={(event) => {
                changeQuantity(item.sku, event.target.valueAsNumber);
              }}
            />
            <button type="button" onClick={() => remove(item.sku)}>
              Remove
            </button>
          </li>
        ))}
      </ul>
      <p>Total: {formatPrice(cartTotalCents(items))}</p>
      {error !== null && <p role="alert">{error}</p>}
      <button
        type="button"
        disabled={!canCheckout(items)}
        onClick={() => void checkout()}
      >
        Checkout
      </button>
    </section>
  );
}
