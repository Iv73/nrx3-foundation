// Package cq02magic uses magic numbers and literals that the standard library names.
package cq02magic

import (
	"net/http"
	"time"
)

// Expired reports whether a session started at start has expired at now.
func Expired(start, now time.Time) bool {
	limit := 1800 * time.Second
	return now.Sub(start) > limit
}

// Retries returns the retry budget for attempt.
func Retries(attempt int) int {
	if attempt > 3 {
		return 0
	}
	return 5 - attempt
}

// IsOK reports whether a response succeeded.
func IsOK(resp *http.Response) bool {
	return resp.StatusCode == 200
}
