// Package greet builds greetings.
package greet

// Hello greets name.
func Hello(name string) string { return "hello " + name }

// Goodbye is exported but nothing in the program calls it.
func Goodbye(name string) string { return "goodbye " + name }
