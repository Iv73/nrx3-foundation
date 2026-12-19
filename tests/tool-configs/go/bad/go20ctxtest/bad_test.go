package go20ctxtest

import (
	"context"
	"testing"
)

func TestAliveWithFreshContext(t *testing.T) {
	if !Alive(context.Background()) {
		t.Error("Alive(context.Background()) = false, want true")
	}
}
