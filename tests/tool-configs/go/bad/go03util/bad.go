// Package util is a meaningless package name.
package util

// Clamp limits v to hi.
func Clamp(v, hi int) int {
	return min(v, hi)
}
