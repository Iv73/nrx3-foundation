// expect: no-restricted-syntax
export function fail(): never {
  throw Error('something went wrong');
}
