// Package cq17exhaustive forgets an enum member in a switch.
package cq17exhaustive

// Color is a traffic light color.
type Color int

// Traffic light colors.
const (
	Red Color = iota
	Amber
	Green
)

// CanGo reports whether traffic may proceed.
func CanGo(c Color) bool {
	switch c {
	case Red:
		return false
	case Green:
		return true
	}
	return false
}
