// Package go23copylock copies a mutex.
package go23copylock

import "sync"

// Counter is guarded by a mutex.
type Counter struct {
	mu sync.Mutex
	n  int
}

// Value returns the count.
func (c Counter) Value() int {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.n
}
