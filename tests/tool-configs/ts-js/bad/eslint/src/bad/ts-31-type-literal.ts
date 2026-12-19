// expect: @typescript-eslint/consistent-type-definitions, @typescript-eslint/array-type
export type Point = { x: number; y: number };

export function xs(points: Array<Point>): number[] {
  return points.map((point) => point.x);
}
