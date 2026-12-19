// expect: jsx-a11y-x/alt-text, jsx-a11y-x/click-events-have-key-events, jsx-a11y-x/no-static-element-interactions, jsx-a11y-x/aria-role, jsx-a11y-x/no-autofocus
import type { ReactElement } from 'react';

export function Banner({
  onClose,
}: {
  readonly onClose: () => void;
}): ReactElement {
  return (
    <div>
      <img src="/banner.png" />
      <div onClick={onClose}>Close</div>
      <span role="pushbutton">More</span>
      <input autoFocus aria-label="Search" />
    </div>
  );
}
