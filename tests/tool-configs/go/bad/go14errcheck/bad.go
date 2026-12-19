// Package go14errcheck ignores errors.
package go14errcheck

import "os"

// Save writes data to path.
func Save(path string, data []byte) {
	os.WriteFile(path, data, 0o600)
}

// Remove removes path.
func Remove(path string) {
	_ = os.Remove(path)
}

// AsString forces a type assertion.
func AsString(v any) string {
	return v.(string)
}
