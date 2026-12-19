// Package cq23dupl duplicates a block of logic.
package cq23dupl

import (
	"errors"
	"strings"
)

// Customer is a customer record.
type Customer struct {
	Name, Email, City string
}

// Supplier is a supplier record.
type Supplier struct {
	Name, Email, City string
}

// ValidateCustomer checks a customer.
func ValidateCustomer(c Customer) error {
	if strings.TrimSpace(c.Name) == "" {
		return errors.New("name is required")
	}
	if !strings.Contains(c.Email, "@") {
		return errors.New("email is invalid")
	}
	if strings.TrimSpace(c.City) == "" {
		return errors.New("city is required")
	}
	if len(c.Name) > len(c.City)+len(c.Email) {
		return errors.New("name is too long")
	}
	return nil
}

// ValidateSupplier checks a supplier.
func ValidateSupplier(s Supplier) error {
	if strings.TrimSpace(s.Name) == "" {
		return errors.New("name is required")
	}
	if !strings.Contains(s.Email, "@") {
		return errors.New("email is invalid")
	}
	if strings.TrimSpace(s.City) == "" {
		return errors.New("city is required")
	}
	if len(s.Name) > len(s.City)+len(s.Email) {
		return errors.New("name is too long")
	}
	return nil
}
