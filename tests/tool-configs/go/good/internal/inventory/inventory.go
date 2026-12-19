// Package inventory tracks the stock level of each product.
package inventory

import (
	"errors"
	"fmt"
	"sync"
)

// ErrUnknownProduct is returned when a product has never been stocked.
var ErrUnknownProduct = errors.New("unknown product")

// ErrInsufficientStock is returned when a removal asks for more units than are in stock.
var ErrInsufficientStock = errors.New("insufficient stock")

// Stock holds the quantity on hand for each product ID. Its zero value is not usable; call NewStock.
// A Stock must not be copied after first use.
type Stock struct {
	mu         sync.Mutex
	quantities map[string]int
}

// NewStock returns an empty stock.
func NewStock() *Stock {
	return &Stock{quantities: make(map[string]int)}
}

// Add puts units of a product into stock.
func (s *Stock) Add(productID string, units int) error {
	if units <= 0 {
		return fmt.Errorf("add %q: units must be positive, got %d", productID, units)
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	s.quantities[productID] += units
	return nil
}

// Remove takes units of a product out of stock.
func (s *Stock) Remove(productID string, units int) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	onHand, ok := s.quantities[productID]
	if !ok {
		return fmt.Errorf("remove %q: %w", productID, ErrUnknownProduct)
	}
	if units > onHand {
		return fmt.Errorf("remove %d of %q with %d on hand: %w", units, productID, onHand, ErrInsufficientStock)
	}
	s.quantities[productID] = onHand - units
	return nil
}

// Quantity reports the units on hand for a product and whether the product is known.
func (s *Stock) Quantity(productID string) (int, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	units, ok := s.quantities[productID]
	return units, ok
}
