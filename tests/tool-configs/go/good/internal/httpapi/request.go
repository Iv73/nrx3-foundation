package httpapi

import (
	"encoding/json"
	"net/http"
)

// decodeStockRequest reads and validates a stock request. When it returns false it has already written the error
// response.
func decodeStockRequest(w http.ResponseWriter, r *http.Request) (stockRequest, bool) {
	if r.Method != http.MethodPost {
		w.Header().Set("Allow", http.MethodPost)
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return stockRequest{}, false
	}
	var req stockRequest
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, maxBodyBytes)).Decode(&req); err != nil {
		http.Error(w, "invalid JSON body", http.StatusBadRequest)
		return stockRequest{}, false
	}
	if err := req.validate(); err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return stockRequest{}, false
	}
	return req, true
}
