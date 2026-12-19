// Package go24unexportedreturn returns an unexported type from an exported function.
package go24unexportedreturn

type config struct{ name string }

// New returns a configuration.
func New(name string) *config { return &config{name: name} }
