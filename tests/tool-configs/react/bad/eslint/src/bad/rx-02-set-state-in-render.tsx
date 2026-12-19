// expect: react-hooks/set-state-in-render
import { useState } from 'react';
import type { ReactElement } from 'react';

export function Echo({ text }: { readonly text: string }): ReactElement {
  const [shown, setShown] = useState('');
  setShown(text);
  return <p>{shown}</p>;
}
