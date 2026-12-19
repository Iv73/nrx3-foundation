// expect: @typescript-eslint/consistent-type-imports
import { Sleep } from '../shared/retry';

export const noWait: Sleep = async () => {
  await Promise.resolve();
};
