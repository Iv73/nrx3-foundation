package inventory

import (
	"fmt"
	"io"
	"slices"
	"strconv"
	"strings"
)

// lowStockThreshold is the quantity at or below which a product is reported as low.
const lowStockThreshold = 5

// LowStock returns the IDs of products at or below the low-stock threshold, sorted.
func (s *Stock) LowStock() []string {
	s.mu.Lock()
	defer s.mu.Unlock()
	var ids []string
	for id, units := range s.quantities {
		if units <= lowStockThreshold {
			ids = append(ids, id)
		}
	}
	slices.Sort(ids)
	return ids
}

// WriteCSV writes one "productID,units" line per product, sorted by product ID.
func (s *Stock) WriteCSV(w io.Writer) error {
	s.mu.Lock()
	ids := make([]string, 0, len(s.quantities))
	for id := range s.quantities {
		ids = append(ids, id)
	}
	snapshot := make(map[string]int, len(s.quantities))
	for id, units := range s.quantities {
		snapshot[id] = units
	}
	s.mu.Unlock()

	slices.Sort(ids)
	var b strings.Builder
	for _, id := range ids {
		b.WriteString(id)
		b.WriteByte(',')
		b.WriteString(strconv.Itoa(snapshot[id]))
		b.WriteByte('\n')
	}
	if _, err := io.WriteString(w, b.String()); err != nil {
		return fmt.Errorf("write stock CSV: %w", err)
	}
	return nil
}
