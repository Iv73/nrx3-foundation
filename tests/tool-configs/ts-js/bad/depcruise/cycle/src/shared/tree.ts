import type { Leaf } from './leaf.js';

export interface Tree {
  readonly leaves: readonly Leaf[];
}
