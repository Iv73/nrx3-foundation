package pricing

import "fmt"

var tiersByName = map[string]Tier{
	"standard": TierStandard,
	"silver":   TierSilver,
	"gold":     TierGold,
}

// ParseTier returns the tier with the given lowercase name.
func ParseTier(name string) (Tier, error) {
	tier, ok := tiersByName[name]
	if !ok {
		return 0, fmt.Errorf("unknown tier name %q", name)
	}
	return tier, nil
}
