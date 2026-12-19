// Package cq01names uses names that hide their meaning.
package cq01names

import "time"

// Retry waits between attempts.
type Retry struct {
	// DelaySecs is the pause between attempts.
	DelaySecs time.Duration
}

// Count returns the number of items.
func Count(items []string) int {
	len := 0
	for range items {
		len++
	}
	return len
}
