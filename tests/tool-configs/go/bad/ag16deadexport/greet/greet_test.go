package greet

import "testing"

func TestGoodbyeAddressesName(t *testing.T) {
	if got := Goodbye("ann"); got != "goodbye ann" {
		t.Errorf("Goodbye(%q) = %q, want %q", "ann", got, "goodbye ann")
	}
}
