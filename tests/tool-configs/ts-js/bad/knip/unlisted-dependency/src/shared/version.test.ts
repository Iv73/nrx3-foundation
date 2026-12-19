import { version } from 'react';
import { expect, it } from 'vitest';

it('runs on React 19', () => {
  expect(version).toMatch(/^19\./);
});
