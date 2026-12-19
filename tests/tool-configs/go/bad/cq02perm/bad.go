// Package cq02perm checks that only file-permission arguments escape the magic-number rule.
package cq02perm

import "os"

// Save writes data with owner-only permissions and pads it to a block size.
func Save(path string, data []byte) error {
	padded := make([]byte, len(data)+512)
	copy(padded, data)
	return os.WriteFile(path, padded, 0o600)
}
