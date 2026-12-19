// expect: @typescript-eslint/naming-convention
import type { ReactElement } from 'react';

export function HTMLPreview({ html }: { readonly html: string }): ReactElement {
  return <pre>{html}</pre>;
}
