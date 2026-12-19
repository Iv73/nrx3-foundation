import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { CartSummary } from './cart/cart-summary';

async function submitOrder(): Promise<void> {
  const response = await fetch('/api/orders', { method: 'POST' });
  if (!response.ok) {
    throw new Error(`The order service answered ${response.status}`);
  }
}

const container = document.getElementById('root');
if (container === null) {
  throw new Error('The page has no #root element');
}

createRoot(container).render(
  <StrictMode>
    <CartSummary initialItems={[]} onCheckout={submitOrder} />
  </StrictMode>,
);
