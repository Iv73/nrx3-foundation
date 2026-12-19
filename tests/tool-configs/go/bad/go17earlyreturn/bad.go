// Package go17earlyreturn nests the normal path.
package go17earlyreturn

import "errors"

// Validate checks name.
func Validate(name string) error {
	if name != "" {
		if len(name) < len("abc") {
			return errors.New("name is too short")
		}
	} else {
		return errors.New("name is required")
	}
	return nil
}
