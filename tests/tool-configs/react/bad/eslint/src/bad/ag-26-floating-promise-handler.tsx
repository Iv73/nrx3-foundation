// expect: @typescript-eslint/no-misused-promises
import type { ReactElement } from 'react';

export function Save({
  save,
}: {
  readonly save: () => Promise<void>;
}): ReactElement {
  return (
    <button type="button" onClick={async () => save()}>
      Save
    </button>
  );
}
