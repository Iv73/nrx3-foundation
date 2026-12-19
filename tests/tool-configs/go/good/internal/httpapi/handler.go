// Package httpapi exposes the stock over HTTP.
package httpapi

import (
	"errors"
	"log/slog"
	"net/http"

	"example.com/shop/internal/inventory"
)

// maxBodyBytes bounds the size of a request body, to refuse oversized payloads.
const maxBodyBytes = 1 << 20

// Remover takes units of a product out of stock.
type Remover interface {
	Remove(productID string, units int) error
}

// Handler serves stock removals.
type Handler struct {
	stock  Remover
	logger *slog.Logger
}

// NewHandler returns a handler that removes units from stock.
func NewHandler(stock Remover, logger *slog.Logger) *Handler {
	return &Handler{stock: stock, logger: logger}
}

type stockRequest struct {
	ProductID string `json:"productId"`
	Units     int    `json:"units"`
}

func (r stockRequest) validate() error {
	if r.ProductID == "" {
		return errors.New("productId is required")
	}
	if r.Units <= 0 {
		return errors.New("units must be positive")
	}
	return nil
}

// ServeHTTP decodes a removal request, applies it and answers 204 on success.
func (h *Handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	req, ok := decodeStockRequest(w, r)
	if !ok {
		return
	}
	err := h.stock.Remove(req.ProductID, req.Units)
	switch {
	case err == nil:
		w.WriteHeader(http.StatusNoContent)
	case errors.Is(err, inventory.ErrUnknownProduct):
		http.Error(w, "unknown product", http.StatusNotFound)
	case errors.Is(err, inventory.ErrInsufficientStock):
		http.Error(w, "insufficient stock", http.StatusConflict)
	default:
		h.logger.ErrorContext(r.Context(), "remove stock", "productId", req.ProductID, "error", err)
		http.Error(w, "internal error", http.StatusInternalServerError)
	}
}
