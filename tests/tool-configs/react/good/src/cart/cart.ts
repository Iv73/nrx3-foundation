export interface CartItem {
  readonly sku: string;
  readonly name: string;
  readonly unitPriceCents: number;
  readonly quantity: number;
}

/** The store ships an order only from this amount on. */
export const MINIMUM_ORDER_CENTS = 2_500;
/** Most units of one product a customer may order. */
export const MAX_QUANTITY_PER_ITEM = 10;

export function cartTotalCents(items: readonly CartItem[]): number {
  return items.reduce(
    (sum, item) => sum + item.unitPriceCents * item.quantity,
    0,
  );
}

/** Tells whether the customer may go to checkout with this cart. */
export function canCheckout(items: readonly CartItem[]): boolean {
  return items.length > 0 && cartTotalCents(items) >= MINIMUM_ORDER_CENTS;
}

/** The cart with the item's quantity changed, kept between 1 and the maximum per item. */
export function withQuantity(
  items: readonly CartItem[],
  sku: string,
  quantity: number,
): CartItem[] {
  const bounded = Math.min(Math.max(quantity, 1), MAX_QUANTITY_PER_ITEM);
  return items.map((item) =>
    item.sku === sku ? { ...item, quantity: bounded } : item,
  );
}
