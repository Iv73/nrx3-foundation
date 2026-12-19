import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import type { CartItem } from './cart';
import { MINIMUM_ORDER_CENTS } from './cart';
import { CartSummary } from './cart-summary';

const LAMP: CartItem = {
  sku: 'LAMP',
  name: 'Lamp',
  unitPriceCents: MINIMUM_ORDER_CENTS,
  quantity: 1,
};

function renderSummary(onCheckout = vi.fn(() => Promise.resolve())): void {
  render(<CartSummary initialItems={[LAMP]} onCheckout={onCheckout} />);
}

describe('CartSummary', () => {
  it('shows the cart total', () => {
    renderSummary();

    expect(screen.getByText('Total: 25.00 $')).toBeDefined();
  });

  it('hands the items to checkout', () => {
    const onCheckout = vi.fn(() => Promise.resolve());
    renderSummary(onCheckout);

    fireEvent.click(screen.getByRole('button', { name: 'Checkout' }));

    expect(onCheckout).toHaveBeenCalledExactlyOnceWith([LAMP]);
  });

  it('removes an item from the list', () => {
    renderSummary();

    fireEvent.click(screen.getByRole('button', { name: 'Remove' }));

    expect(screen.queryByText('Lamp')).toBeNull();
  });
});
