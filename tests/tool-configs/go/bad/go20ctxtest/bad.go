// Package go20ctxtest is tested with a background context.
package go20ctxtest

import "context"

// Alive reports whether ctx is still alive.
func Alive(ctx context.Context) bool { return ctx.Err() == nil }
