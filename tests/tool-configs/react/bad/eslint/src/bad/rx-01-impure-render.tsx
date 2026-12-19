// expect: react-hooks/purity
import type { ReactElement } from 'react';

export function Stamp(): ReactElement {
  const now = Date.now();
  return <time>{now}</time>;
}
