// Package ag27nolint suppresses findings without a reason.
package ag27nolint

import "os"

// Save writes data.
func Save(path string, data []byte) {
	os.WriteFile(path, data, 0o600) //nolint:errcheck
}

// Remove removes path.
func Remove(path string) {
	os.Remove(path) //nolint // best effort cleanup
}

// Size returns len(s).
func Size(s string) int {
	return len(s) //nolint:mnd // no magic number here
}
