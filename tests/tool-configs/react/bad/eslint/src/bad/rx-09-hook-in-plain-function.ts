// expect: react-hooks/rules-of-hooks
import { useState } from 'react';

export function readInitialCount(): number {
  const [count] = useState(0);
  return count;
}
