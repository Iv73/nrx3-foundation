// Package go18errorlint compares errors without errors.Is.
package go18errorlint

import (
	"errors"
	"io"
)

// AtEnd reports whether err means end of input.
func AtEnd(err error) bool {
	return err == io.EOF
}

// ErrBusy is returned when the resource is busy.
var ErrBusy = errors.New("busy")

// Check returns nil even though err is set.
func Check(err error) error {
	if err != nil {
		return nil
	}
	return ErrBusy
}
