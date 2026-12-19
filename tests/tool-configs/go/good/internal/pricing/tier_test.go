package pricing

import "testing"

func TestParseTierAcceptsKnownNames(t *testing.T) {
	tests := []struct {
		name string
		want Tier
	}{
		{name: "standard", want: TierStandard},
		{name: "silver", want: TierSilver},
		{name: "gold", want: TierGold},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := ParseTier(tt.name)
			if err != nil {
				t.Fatalf("ParseTier(%q) error = %v, want nil", tt.name, err)
			}
			if got != tt.want {
				t.Errorf("ParseTier(%q) = %v, want %v", tt.name, got, tt.want)
			}
		})
	}
}

func TestParseTierRejectsUnknownName(t *testing.T) {
	if _, err := ParseTier("platinum"); err == nil {
		t.Error(`ParseTier("platinum") error = nil, want an error`)
	}
}
