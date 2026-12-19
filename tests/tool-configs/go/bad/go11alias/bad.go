// Package go11alias renames an import to its own name.
package go11alias

import strings "strings"

// Upper upper-cases s.
func Upper(s string) string { return strings.ToUpper(s) }
