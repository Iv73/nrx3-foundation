// Package go16nilnil returns an in-band nil.
package go16nilnil

// User is a user.
type User struct{ Name string }

// Find returns nil, nil when the user is missing.
func Find(users map[string]*User, name string) (*User, error) {
	u, ok := users[name]
	if !ok {
		return nil, nil
	}
	return u, nil
}
