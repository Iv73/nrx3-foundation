// Package cq02repeated repeats a string literal instead of naming it.
package cq02repeated

// Kind classifies a code.
func Kind(code string) string {
	switch code {
	case "A":
		return "customer-premium"
	case "B":
		return "customer-premium"
	case "C":
		return "customer-premium"
	}
	return "customer-standard"
}
