package inventory

import (
	"errors"
	"testing"
)

func stockWith(t *testing.T, productID string, units int) *Stock {
	t.Helper()
	s := NewStock()
	if err := s.Add(productID, units); err != nil {
		t.Fatalf("Add(%q, %d) setup failed: %v", productID, units, err)
	}
	return s
}

func TestAddRejectsNonPositiveUnits(t *testing.T) {
	tests := []struct {
		name  string
		units int
	}{
		{name: "zero", units: 0},
		{name: "negative", units: -3},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if err := NewStock().Add("apple", tt.units); err == nil {
				t.Errorf("Add(%q, %d) = nil, want an error", "apple", tt.units)
			}
		})
	}
}

func TestRemoveDecreasesQuantity(t *testing.T) {
	s := stockWith(t, "apple", 10)
	if err := s.Remove("apple", 4); err != nil {
		t.Fatalf("Remove(%q, 4) = %v, want nil", "apple", err)
	}
	if got, _ := s.Quantity("apple"); got != 6 {
		t.Errorf("Quantity(%q) = %d, want 6", "apple", got)
	}
}

func TestRemoveFailures(t *testing.T) {
	tests := []struct {
		name      string
		productID string
		units     int
		want      error
	}{
		{name: "unknown product", productID: "pear", units: 1, want: ErrUnknownProduct},
		{name: "more than on hand", productID: "apple", units: 11, want: ErrInsufficientStock},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			s := stockWith(t, "apple", 10)
			if err := s.Remove(tt.productID, tt.units); !errors.Is(err, tt.want) {
				t.Errorf("Remove(%q, %d) = %v, want %v", tt.productID, tt.units, err, tt.want)
			}
		})
	}
}
