// Package go11imports mixes standard and other imports in one group.
package go11imports

import (
	"example.com/bad/go02naming"
	"strings"
)

// Fits reports whether the trimmed name fits.
func Fits(name string) bool {
	return go02naming.Fits(strings.TrimSpace(name))
}
