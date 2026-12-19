// Package go28any uses interface{}, %s with quotes and a useless break.
package go28any

import "fmt"

// Describe describes v.
func Describe(v interface{}) string {
	switch v.(type) {
	case string:
		return fmt.Sprintf("\"%s\"", v)
	default:
		break
	}
	return "other"
}
