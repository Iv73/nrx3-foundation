// Package go04receiver names receivers badly.
package go04receiver

// Counter counts.
type Counter struct{ n int }

// Inc increments the counter.
func (this *Counter) Inc() { this.n++ }

// Value returns the count.
func (counter *Counter) Value() int { return counter.n }
