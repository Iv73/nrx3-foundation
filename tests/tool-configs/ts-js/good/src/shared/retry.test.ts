import { describe, expect, it, vi } from 'vitest';

import { RetryExhaustedError, Retrier } from './retry.js';

const POLICY = { attempts: 3, delayMs: 50 };

function noWait(): Promise<void> {
  return Promise.resolve();
}

describe('Retrier', () => {
  it('returns the result of the first successful attempt', async () => {
    const operation = vi
      .fn<() => Promise<string>>()
      .mockRejectedValueOnce(new Error('busy'))
      .mockResolvedValue('ok');

    await expect(new Retrier(POLICY, noWait).run(operation)).resolves.toBe(
      'ok',
    );
  });

  it('waits the policy delay between attempts', async () => {
    const sleep = vi.fn(noWait);
    const operation = vi
      .fn<() => Promise<string>>()
      .mockRejectedValueOnce(new Error('busy'))
      .mockResolvedValue('ok');

    await new Retrier(POLICY, sleep).run(operation);

    expect(sleep).toHaveBeenCalledExactlyOnceWith(POLICY.delayMs);
  });

  it('gives up once every attempt failed', async () => {
    const operation = vi
      .fn<() => Promise<string>>()
      .mockRejectedValue(new Error('down'));

    await expect(
      new Retrier(POLICY, noWait).run(operation),
    ).rejects.toBeInstanceOf(RetryExhaustedError);
  });
});
