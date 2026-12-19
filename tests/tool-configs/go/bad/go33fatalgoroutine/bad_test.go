package go33fatalgoroutine

import "testing"

func TestSquareFromGoroutine(t *testing.T) {
	done := make(chan struct{})
	go func() {
		defer close(done)
		if Square(3) != 9 {
			t.Fatal("Square(3) != 9")
		}
	}()
	<-done
}
