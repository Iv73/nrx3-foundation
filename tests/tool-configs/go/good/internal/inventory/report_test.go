package inventory

import (
	"slices"
	"strings"
	"testing"
)

func TestLowStockListsProductsAtOrBelowThreshold(t *testing.T) {
	s := NewStock()
	for id, units := range map[string]int{"apple": 2, "pear": 5, "plum": 6} {
		if err := s.Add(id, units); err != nil {
			t.Fatalf("Add(%q, %d) setup failed: %v", id, units, err)
		}
	}
	want := []string{"apple", "pear"}
	if got := s.LowStock(); !slices.Equal(got, want) {
		t.Errorf("LowStock() = %v, want %v", got, want)
	}
}

func TestWriteCSVSortsByProductID(t *testing.T) {
	s := stockWith(t, "pear", 3)
	if err := s.Add("apple", 7); err != nil {
		t.Fatalf("Add setup failed: %v", err)
	}
	var b strings.Builder
	if err := s.WriteCSV(&b); err != nil {
		t.Fatalf("WriteCSV() = %v, want nil", err)
	}
	if got, want := b.String(), "apple,7\npear,3\n"; got != want {
		t.Errorf("WriteCSV() wrote %q, want %q", got, want)
	}
}
