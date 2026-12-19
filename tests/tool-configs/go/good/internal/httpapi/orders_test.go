package httpapi

import (
	"context"
	"errors"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"testing"

	"example.com/shop/internal/store"
)

type fakeOrders struct {
	orders []store.Order
	err    error
}

func (f fakeOrders) ByCustomer(_ context.Context, _ int64) ([]store.Order, error) {
	return f.orders, f.err
}

func TestOrdersStatus(t *testing.T) {
	tests := []struct {
		name   string
		query  string
		lister fakeOrders
		want   int
	}{
		{name: "known customer", query: "customer=7", lister: fakeOrders{orders: []store.Order{{ID: 1, CustomerID: 7}}}, want: http.StatusOK},
		{name: "non-numeric customer", query: "customer=x", want: http.StatusBadRequest},
		{name: "store failure", query: "customer=7", lister: fakeOrders{err: errors.New("connection reset")}, want: http.StatusInternalServerError},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			handler := NewOrdersHandler(tt.lister, slog.New(slog.NewTextHandler(io.Discard, nil)))
			req := httptest.NewRequestWithContext(t.Context(), http.MethodGet, "/orders?"+tt.query, http.NoBody)
			rec := httptest.NewRecorder()
			handler.ServeHTTP(rec, req)
			if rec.Code != tt.want {
				t.Errorf("ServeHTTP(%q) status = %d, want %d", tt.query, rec.Code, tt.want)
			}
		})
	}
}
