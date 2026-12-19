package pricing

import (
	"errors"
	"testing"
)

func TestTotalAppliesTierDiscount(t *testing.T) {
	tests := []struct {
		name     string
		subtotal Cents
		tier     Tier
		want     Cents
	}{
		{name: "standard pays full price", subtotal: 2000, tier: TierStandard, want: 2000},
		{name: "silver saves five percent", subtotal: 2000, tier: TierSilver, want: 1900},
		{name: "gold saves ten percent", subtotal: 2000, tier: TierGold, want: 1800},
		{name: "discount rounds down", subtotal: 999, tier: TierGold, want: 900},
		{name: "zero subtotal", subtotal: 0, tier: TierGold, want: 0},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := Total(tt.subtotal, tt.tier)
			if err != nil {
				t.Fatalf("Total(%d, %v) error = %v, want nil", tt.subtotal, tt.tier, err)
			}
			if got != tt.want {
				t.Errorf("Total(%d, %v) = %d, want %d", tt.subtotal, tt.tier, got, tt.want)
			}
		})
	}
}

func TestTotalRejectsNegativeSubtotal(t *testing.T) {
	if _, err := Total(-1, TierStandard); !errors.Is(err, ErrNegativeAmount) {
		t.Errorf("Total(-1, TierStandard) error = %v, want %v", err, ErrNegativeAmount)
	}
}

func TestDiscountPercentRejectsUnknownTier(t *testing.T) {
	if _, err := DiscountPercent(Tier(42)); err == nil {
		t.Error("DiscountPercent(Tier(42)) error = nil, want an error")
	}
}

func TestDiscountPercentPerTier(t *testing.T) {
	tests := []struct {
		name string
		tier Tier
		want int
	}{
		{name: "standard has no discount", tier: TierStandard, want: 0},
		{name: "silver", tier: TierSilver, want: 5},
		{name: "gold", tier: TierGold, want: 10},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := DiscountPercent(tt.tier)
			if err != nil {
				t.Fatalf("DiscountPercent(%v) error = %v, want nil", tt.tier, err)
			}
			if got != tt.want {
				t.Errorf("DiscountPercent(%v) = %d, want %d", tt.tier, got, tt.want)
			}
		})
	}
}
