// Command app prints a greeting.
package main

import (
	"fmt"

	"example.com/deadexport/greet"
)

func main() {
	fmt.Println(greet.Hello("world"))
}
