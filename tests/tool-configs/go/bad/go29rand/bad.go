// Package go29rand makes keys with math/rand.
package go29rand

import "math/rand/v2"

// NewKey returns a session key.
func NewKey() uint64 {
	return rand.Uint64()
}
