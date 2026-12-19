// expect: no-extend-native
Object.defineProperty(Array.prototype, 'isEmpty', {
  value(this: unknown[]): boolean {
    return this.length === 0;
  },
});
