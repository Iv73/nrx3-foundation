// Package go15errstring capitalizes error strings.
package go15errstring

import "errors"

// ErrEmpty is returned for an empty input.
var ErrEmpty = errors.New("Input is empty.")
