// expect: import-x/no-mutable-exports
export let counter = 0;

export function increment(): void {
  counter += 1;
}
