// Package go05initialism mixes the case of initialisms.
package go05initialism

// UserId identifies a user.
type UserId string

// ProfileUrl returns the profile address of a user.
func ProfileUrl(id UserId) string {
	return "https://example.com/u/" + string(id)
}
