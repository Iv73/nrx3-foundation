/** Formats an amount in cents as dollars. Nothing imports this file any more. */
export function formatCents(cents: number): string {
  return `${(cents / 100).toFixed(2)} $`;
}
