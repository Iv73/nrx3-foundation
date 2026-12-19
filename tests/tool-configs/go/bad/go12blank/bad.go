// Package go12blank uses a blank import outside main and tests.
package go12blank

import (
	_ "embed"
	"strings"
)

// Upper upper-cases s.
func Upper(s string) string { return strings.ToUpper(s) }
