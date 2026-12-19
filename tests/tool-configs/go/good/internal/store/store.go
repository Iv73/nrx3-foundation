// Package store reads orders from a SQL database.
package store

import (
	"context"
	"database/sql"
	"fmt"
)

// Order is one customer order.
type Order struct {
	ID         int64
	CustomerID int64
	TotalCents int64
}

// Orders reads orders from a database handle.
type Orders struct {
	db *sql.DB
}

// NewOrders returns an order reader over db.
func NewOrders(db *sql.DB) *Orders {
	return &Orders{db: db}
}

// ByCustomer returns the orders of one customer, oldest first.
func (o *Orders) ByCustomer(ctx context.Context, customerID int64) ([]Order, error) {
	rows, err := o.db.QueryContext(ctx,
		`SELECT id, customer_id, total_cents FROM orders WHERE customer_id = $1 ORDER BY id`, customerID)
	if err != nil {
		return nil, fmt.Errorf("query orders of customer %d: %w", customerID, err)
	}
	defer rows.Close()

	var orders []Order
	for rows.Next() {
		var order Order
		if err := rows.Scan(&order.ID, &order.CustomerID, &order.TotalCents); err != nil {
			return nil, fmt.Errorf("scan order of customer %d: %w", customerID, err)
		}
		orders = append(orders, order)
	}
	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("read orders of customer %d: %w", customerID, err)
	}
	return orders, nil
}
