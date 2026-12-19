// expect: @typescript-eslint/ban-ts-comment
export function length(value: string): number {
  // @ts-ignore -- old typings
  return value.length;
}
