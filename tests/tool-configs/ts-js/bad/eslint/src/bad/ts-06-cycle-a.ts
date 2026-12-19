// expect: import-x/no-cycle
import { pong } from './ts-06-cycle-b';

export function ping(depth: number): number {
  return depth <= 0 ? 0 : pong(depth - 1);
}
