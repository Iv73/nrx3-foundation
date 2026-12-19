// expect: no-object-constructor, @typescript-eslint/no-array-constructor
export function emptyRecord(): object {
  return new Object();
}

export function pair(): string[] {
  return Array('left', 'right');
}
