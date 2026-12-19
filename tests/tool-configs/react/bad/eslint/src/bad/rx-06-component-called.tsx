// expect: react-hooks/capitalized-calls
import type { ReactElement } from 'react';

function Header(): ReactElement {
  return <h1>Cart</h1>;
}

export function Page(): ReactElement {
  return <main>{Header()}</main>;
}
