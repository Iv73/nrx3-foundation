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

func newTestHandler(t *testing.T) *Handler {
	t.Helper()
	stock := inventory.NewStock()
	if err := stock.Add("apple", 3); err != nil {
		t.Fatalf("Add setup failed: %v", err)
	}
	return NewHandler(stock, slog.New(slog.NewTextHandler(io.Discard, nil)))
}

func TestServeHTTPStatus(t *testing.T) {
	tests := []struct {
		name   string
		method string
		body   string
		want   int
	}{
		{name: "valid removal", method: http.MethodPost, body: `{"productId":"apple","units":2}`, want: http.StatusNoContent},
		{name: "wrong method", method: http.MethodGet, body: "", want: http.StatusMethodNotAllowed},
		{name: "malformed JSON", method: http.MethodPost, body: `{`, want: http.StatusBadRequest},
		{name: "missing product", method: http.MethodPost, body: `{"units":2}`, want: http.StatusBadRequest},
		{name: "unknown product", method: http.MethodPost, body: `{"productId":"pear","units":1}`, want: http.StatusNotFound},
		{name: "too many units", method: http.MethodPost, body: `{"productId":"apple","units":9}`, want: http.StatusConflict},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := httptest.NewRequestWithContext(t.Context(), tt.method, "/stock/remove", strings.NewReader(tt.body))
			rec := httptest.NewRecorder()
			newTestHandler(t).ServeHTTP(rec, req)
			if rec.Code != tt.want {
				t.Errorf("ServeHTTP(%s %s) status = %d, want %d", tt.method, tt.body, rec.Code, tt.want)
			}
		})
	}
}
