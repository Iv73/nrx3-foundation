package httpapi

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestQuoteStatus(t *testing.T) {
	tests := []struct {
		name  string
		query string
		want  int
	}{
		{name: "valid quote", query: "subtotal=2000&tier=gold", want: http.StatusOK},
		{name: "non-numeric subtotal", query: "subtotal=abc&tier=gold", want: http.StatusBadRequest},
		{name: "unknown tier", query: "subtotal=2000&tier=platinum", want: http.StatusBadRequest},
		{name: "negative subtotal", query: "subtotal=-5&tier=gold", want: http.StatusBadRequest},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := httptest.NewRequestWithContext(t.Context(), http.MethodGet, "/quote?"+tt.query, http.NoBody)
			rec := httptest.NewRecorder()
			Quote(rec, req)
			if rec.Code != tt.want {
				t.Errorf("Quote(%q) status = %d, want %d", tt.query, rec.Code, tt.want)
			}
		})
	}
}

func TestQuoteBody(t *testing.T) {
	req := httptest.NewRequestWithContext(t.Context(), http.MethodGet, "/quote?subtotal=2000&tier=gold", http.NoBody)
	rec := httptest.NewRecorder()
	Quote(rec, req)
	if got, want := rec.Body.String(), `{"totalCents":1800}`; got != want {
		t.Errorf("Quote body = %s, want %s", got, want)
	}
}
