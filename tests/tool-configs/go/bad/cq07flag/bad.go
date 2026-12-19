// Package cq07flag switches behaviour on a boolean parameter.
package cq07flag

import "strings"

// Format formats name, in upper case when upper is set.
func Format(name string, upper bool) string {
	if upper {
		return strings.ToUpper(name)
	}
	return strings.ToLower(name)
}
