// expect: no-warning-comments
// TODO: handle refunds
export function refund(): void {
  throw new Error('Refunds are not supported');
}
