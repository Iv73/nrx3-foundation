// expect: import-x/no-cycle
import { ping } from './ts-06-cycle-a';

export function pong(depth: number): number {
  return depth <= 0 ? 0 : ping(depth - 1);
}
