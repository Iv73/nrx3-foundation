// expect: @typescript-eslint/no-explicit-any
function unwrap(value: any): unknown {
  return value;
}

export function parse(text: string): unknown {
  return unwrap(JSON.parse(text));
}
