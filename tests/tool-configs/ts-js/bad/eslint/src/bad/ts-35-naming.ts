// expect: @typescript-eslint/naming-convention
export function loadHTTPUrl(path: string): string {
  return `https://example.test/${path}`;
}

export enum Color {
  Red = 'red',
}
