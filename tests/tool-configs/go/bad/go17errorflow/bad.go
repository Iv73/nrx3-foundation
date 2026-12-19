// Package go17errorflow keeps the normal path in an else.
package go17errorflow

import "strconv"

// Double parses s and doubles it.
func Double(s string) (int, error) {
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, err
	} else {
		return n + n, nil
	}
}
