package httpapi

import (
	"encoding/json"
	"net/http"
	"strconv"

	"example.com/shop/internal/pricing"
)

type quoteResponse struct {
	TotalCents pricing.Cents `json:"totalCents"`
}

// Quote answers GET /quote?subtotal=<cents>&tier=<name> with the discounted total.
func Quote(w http.ResponseWriter, r *http.Request) {
	query := r.URL.Query()
	subtotal, err := strconv.ParseInt(query.Get("subtotal"), 10, 64)
	if err != nil {
		http.Error(w, "subtotal must be an integer number of cents", http.StatusBadRequest)
		return
	}
	tier, err := pricing.ParseTier(query.Get("tier"))
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	total, err := pricing.Total(pricing.Cents(subtotal), tier)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	writeJSON(w, quoteResponse{TotalCents: total})
}

// writeJSON answers 200 with v encoded as JSON. An encoding failure after the header is sent can only be logged by
// the server, so it is reported through http.Error before any byte is written.
func writeJSON(w http.ResponseWriter, v any) {
	body, err := json.Marshal(v)
	if err != nil {
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	if _, err := w.Write(body); err != nil {
		// The client has gone away; there is nobody left to tell.
		return
	}
}
