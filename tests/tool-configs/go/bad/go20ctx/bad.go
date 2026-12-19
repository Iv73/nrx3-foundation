// Package go20ctx puts the context after another parameter.
package go20ctx

import "context"

// Load loads id.
func Load(id string, ctx context.Context) error {
	return ctx.Err()
}
