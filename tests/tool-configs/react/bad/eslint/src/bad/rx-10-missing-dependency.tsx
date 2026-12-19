// expect: react-hooks/exhaustive-deps
import { useEffect } from 'react';
import type { ReactElement } from 'react';

export function Title({ text }: { readonly text: string }): ReactElement {
  useEffect(() => {
    document.title = text;
  }, []);
  return <h1>{text}</h1>;
}
