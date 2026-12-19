// Package ag16unreachable keeps unreachable code and unread assignments.
package ag16unreachable

// Twice doubles n.
func Twice(n int) int {
	total := n
	total = n + n
	return total
	total = 0
	return total
}
