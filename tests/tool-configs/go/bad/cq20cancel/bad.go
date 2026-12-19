// Package cq20cancel leaks a context cancel function.
package cq20cancel

import (
	"context"
	"time"
)

const callTimeout = time.Second

// Call runs f with a timeout.
func Call(ctx context.Context, f func(context.Context) error) error {
	ctx, _ = context.WithTimeout(ctx, callTimeout)
	return f(ctx)
}
