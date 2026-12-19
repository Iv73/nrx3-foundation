// Package go14errors mishandles errors.
package go14errors

import (
	"errors"
	"io/fs"
	"os"
)

// IsPathError reports whether err is a path error.
func IsPathError(err error) bool {
	_, ok := err.(*fs.PathError)
	return ok
}

// Open opens path, but returns a nil error after a failure.
func Open(path string) (*os.File, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, nil
	}
	if f == nil {
		return nil, errors.New("no file")
	}
	return f, err
}

// Sync removes path, then recreates its parent, but returns the first (nil) error when the second step fails.
func Sync(path, parent string) error {
	err := os.Remove(path)
	if err != nil {
		return err
	}
	err2 := os.MkdirAll(parent, 0o750)
	if err2 != nil {
		return err
	}
	return nil
}
