// Package go13errorlast returns error first.
package go13errorlast

import "strconv"

// Parse parses s.
func Parse(s string) (error, int) {
	n, err := strconv.Atoi(s)
	return err, n
}
