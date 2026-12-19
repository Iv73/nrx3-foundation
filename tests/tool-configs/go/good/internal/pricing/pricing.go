// Package pricing computes order totals from a customer's loyalty tier.
package pricing

import (
	"errors"
	"fmt"
)

// Tier is a customer's loyalty level.
type Tier int

// Loyalty tiers, from lowest to highest.
const (
	TierStandard Tier = iota
	TierSilver
	TierGold
)

const (
	silverDiscountPercent = 5
	goldDiscountPercent   = 10
	percentDenominator    = 100
)

// ErrNegativeAmount is returned when an amount below zero is priced.
var ErrNegativeAmount = errors.New("amount must not be negative")

// Cents is an amount of money in hundredths of the currency unit.
type Cents int64

// DiscountPercent returns the discount granted to a tier, in percent.
func DiscountPercent(tier Tier) (int, error) {
	switch tier {
	case TierStandard:
		return 0, nil
	case TierSilver:
		return silverDiscountPercent, nil
	case TierGold:
		return goldDiscountPercent, nil
	default:
		return 0, fmt.Errorf("unknown tier %d", tier)
	}
}

// Total applies the tier's discount to subtotal, rounding the discount down.
func Total(subtotal Cents, tier Tier) (Cents, error) {
	if subtotal < 0 {
		return 0, fmt.Errorf("total of %d: %w", subtotal, ErrNegativeAmount)
	}
	percent, err := DiscountPercent(tier)
	if err != nil {
		return 0, fmt.Errorf("total of %d: %w", subtotal, err)
	}
	discount := subtotal * Cents(percent) / percentDenominator
	return subtotal - discount, nil
}
