package httpapi

import (
	"log/slog"
	"net/http"
)

// Adder puts units of a product into stock.
type Adder interface {
	Add(productID string, units int) error
}

// RestockHandler serves stock additions.
type RestockHandler struct {
	stock  Adder
	logger *slog.Logger
}

// NewRestockHandler returns a handler that adds units to stock.
func NewRestockHandler(stock Adder, logger *slog.Logger) *RestockHandler {
	return &RestockHandler{stock: stock, logger: logger}
}

// ServeHTTP decodes a restock request, applies it and answers 204 on success.
func (h *RestockHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	req, ok := decodeStockRequest(w, r)
	if !ok {
		return
	}
	if err := h.stock.Add(req.ProductID, req.Units); err != nil {
		h.logger.ErrorContext(r.Context(), "restock", "productId", req.ProductID, "error", err)
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}
