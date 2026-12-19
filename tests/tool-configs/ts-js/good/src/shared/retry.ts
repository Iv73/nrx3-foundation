/** Waits the given number of milliseconds. Injected so tests do not wait for real. */
export type Sleep = (milliseconds: number) => Promise<void>;

export interface RetryPolicy {
  readonly attempts: number;
  readonly delayMs: number;
}

/** Thrown when every attempt failed; `cause` holds the last failure. */
export class RetryExhaustedError extends Error {
  public constructor(attempts: number, options: ErrorOptions) {
    super(`Gave up after ${String(attempts)} attempts`, options);
    this.name = 'RetryExhaustedError';
  }
}

/** Runs `operation` until it succeeds or the policy's attempts are spent. */
export class Retrier {
  public constructor(
    private readonly policy: RetryPolicy,
    private readonly sleep: Sleep,
  ) {}

  public async run<T>(operation: () => Promise<T>): Promise<T> {
    let lastError: unknown;
    for (let attempt = 1; attempt <= this.policy.attempts; attempt += 1) {
      try {
        return await operation();
      } catch (error) {
        lastError = error;
      }
      if (attempt < this.policy.attempts) {
        await this.sleep(this.policy.delayMs);
      }
    }
    throw new RetryExhaustedError(this.policy.attempts, { cause: lastError });
  }
}
