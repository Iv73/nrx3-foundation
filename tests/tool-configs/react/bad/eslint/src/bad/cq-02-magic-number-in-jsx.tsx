// expect: nrx3/no-magic-numbers
import type { ReactElement } from 'react';

export function Comment(): ReactElement {
  return <textarea aria-label="Comment" maxLength={280} />;
}
