// Package go02errname names an error variable without the Err prefix.
package go02errname

import "errors"

// NotFound is returned when nothing matches.
var NotFound = errors.New("not found")
