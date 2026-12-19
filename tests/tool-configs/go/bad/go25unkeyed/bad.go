// Package go25unkeyed uses an unkeyed literal of another package's struct.
package go25unkeyed

import "net"

// Loopback returns the loopback address on port.
func Loopback(port int) *net.TCPAddr {
	return &net.TCPAddr{net.IPv4(127, 0, 0, 1), port, ""}
}
