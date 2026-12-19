// expect: @typescript-eslint/explicit-module-boundary-types
export function Hello({ name }: { readonly name: string }) {
  return <p>Hello {name}</p>;
}
