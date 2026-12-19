// expect: @typescript-eslint/no-unnecessary-condition
export function displayName(name: string): string {
  return name ?? 'anonymous';
}
