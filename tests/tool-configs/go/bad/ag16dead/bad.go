// Package ag16dead keeps dead code.
package ag16dead

import "strings"

// Normalize trims and lower-cases s.
func Normalize(s string) string {
	result := ""
	result = strings.TrimSpace(s)
	return strings.ToLower(result)
}

func unusedHelper() string { return "x" }

func label(prefix, s string) string { return "item: " + s }

// Label labels s.
func Label(s string) string { return label("ignored", s) }
