package httpapi

import (
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	"example.com/shop/internal/inventory"
)

func TestRestockAddsUnits(t *testing.T) {
	stock := inventory.NewStock()
	handler := NewRestockHandler(stock, slog.New(slog.NewTextHandler(io.Discard, nil)))
	body := `{"productId":"apple","units":4}`
	req := httptest.NewRequestWithContext(t.Context(), http.MethodPost, "/stock/add", strings.NewReader(body))
	rec := httptest.NewRecorder()

	handler.ServeHTTP(rec, req)

	if rec.Code != http.StatusNoContent {
		t.Fatalf("ServeHTTP(POST %s) status = %d, want %d", body, rec.Code, http.StatusNoContent)
	}
	if got, _ := stock.Quantity("apple"); got != 4 {
		t.Errorf("Quantity(%q) after restock = %d, want 4", "apple", got)
	}
}
