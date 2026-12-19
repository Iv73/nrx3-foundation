// Package go19deepexit exits the program from a library.
package go19deepexit

import (
	"log"
	"strconv"
)

// MustParse parses s or stops the program.
func MustParse(s string) int {
	n, err := strconv.Atoi(s)
	if err != nil {
		log.Fatal(err)
	}
	return n
}
