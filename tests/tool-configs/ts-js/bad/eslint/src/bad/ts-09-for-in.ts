// expect: guard-for-in
export function keysOf(record: Record<string, number>): string[] {
  const keys: string[] = [];
  for (const key in record) {
    keys.push(key);
  }
  return keys;
}
