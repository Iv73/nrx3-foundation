// expect: react-hooks/rules-of-hooks
import { useState } from 'react';
import type { ReactElement } from 'react';

export function Badge({
  visible,
}: {
  readonly visible: boolean;
}): ReactElement | null {
  if (!visible) {
    return null;
  }
  const [count] = useState(0);
  return <span>{count}</span>;
}
