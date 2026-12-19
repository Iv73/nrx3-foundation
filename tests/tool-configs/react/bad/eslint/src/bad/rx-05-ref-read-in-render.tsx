// expect: react-hooks/refs
import { useRef } from 'react';
import type { ReactElement } from 'react';

export function Counter(): ReactElement {
  const renders = useRef(0);
  return <p>{renders.current}</p>;
}
