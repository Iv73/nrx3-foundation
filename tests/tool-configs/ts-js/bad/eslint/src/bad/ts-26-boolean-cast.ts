// expect: no-extra-boolean-cast
export function hasName(name: string | undefined): boolean {
  if (!!name) {
    return true;
  }
  return false;
}
