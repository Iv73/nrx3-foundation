// expect: @typescript-eslint/consistent-type-assertions
interface Point {
  readonly x: number;
  readonly y: number;
}

export function origin(): Point {
  return { x: 0 } as Point;
}
