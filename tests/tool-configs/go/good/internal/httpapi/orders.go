package httpapi

import (
	"context"
	"log/slog"
	"net/http"
	"strconv"

	"example.com/shop/internal/store"
)

// OrderLister lists the orders of a customer.
type OrderLister interface {
	ByCustomer(ctx context.Context, customerID int64) ([]store.Order, error)
}

// OrdersHandler answers GET /orders?customer=<id>.
type OrdersHandler struct {
	orders OrderLister
	logger *slog.Logger
}

// NewOrdersHandler returns a handler that lists a customer's orders.
func NewOrdersHandler(orders OrderLister, logger *slog.Logger) *OrdersHandler {
	return &OrdersHandler{orders: orders, logger: logger}
}

// ServeHTTP writes the customer's orders as JSON.
func (h *OrdersHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	customerID, err := strconv.ParseInt(r.URL.Query().Get("customer"), 10, 64)
	if err != nil {
		http.Error(w, "customer must be an integer ID", http.StatusBadRequest)
		return
	}
	orders, err := h.orders.ByCustomer(r.Context(), customerID)
	if err != nil {
		h.logger.ErrorContext(r.Context(), "list orders", "customer", customerID, "error", err)
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	writeJSON(w, orders)
}
