// Package go02naming uses underscores and ALL_CAPS in names.
package go02naming

// MAX_LENGTH is the longest accepted name.
const MAX_LENGTH = 64

// Fits reports whether name fits.
func Fits(name string) bool {
	return len(name) <= MAX_LENGTH
}
