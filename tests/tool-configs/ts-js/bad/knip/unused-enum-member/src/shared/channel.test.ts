import { expect, it } from 'vitest';

import { Channel } from './channel.js';

it('names the email channel', () => {
  expect(Channel.EMAIL).toBe('email');
});
