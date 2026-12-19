// Command shop serves the stock API.
package main

import (
	"context"
	"database/sql"
	"errors"
	"flag"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"strconv"
	"syscall"
	"time"

	"example.com/shop/internal/httpapi"
	"example.com/shop/internal/inventory"
	"example.com/shop/internal/store"
	_ "github.com/lib/pq" // registers the "postgres" database/sql driver
)

const (
	readHeaderTimeout = 5 * time.Second
	shutdownTimeout   = 10 * time.Second
)

func main() {
	addr := flag.String("addr", ":8080", "address to listen on")
	dsn := flag.String("dsn", "", "PostgreSQL connection string")
	pidFile := flag.String("pidfile", "", "file to write the process ID to (none when empty)")
	flag.Parse()

	logger := slog.New(slog.NewJSONHandler(os.Stderr, nil))
	if *pidFile != "" {
		if err := os.WriteFile(*pidFile, []byte(strconv.Itoa(os.Getpid())), 0o600); err != nil {
			logger.Error("write pid file", "path", *pidFile, "error", err)
			os.Exit(1)
		}
	}
	if err := run(*addr, *dsn, logger); err != nil {
		logger.Error("shop stopped", "error", err)
		os.Exit(1)
	}
}

// run serves until SIGINT or SIGTERM, then shuts the server down gracefully.
func run(addr, dsn string, logger *slog.Logger) error {
	db, err := sql.Open("postgres", dsn)
	if err != nil {
		return fmt.Errorf("open database: %w", err)
	}
	defer func() {
		if err := db.Close(); err != nil {
			logger.Error("close database", "error", err)
		}
	}()

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	mux := http.NewServeMux()
	stock := inventory.NewStock()
	mux.Handle("/stock/remove", httpapi.NewHandler(stock, logger))
	mux.Handle("/stock/add", httpapi.NewRestockHandler(stock, logger))
	mux.HandleFunc("/quote", httpapi.Quote)
	mux.Handle("/orders", httpapi.NewOrdersHandler(store.NewOrders(db), logger))
	server := &http.Server{Addr: addr, Handler: mux, ReadHeaderTimeout: readHeaderTimeout}

	serveErr := make(chan error, 1)
	go func() {
		// Exits when the server is shut down below or fails to start.
		serveErr <- server.ListenAndServe()
	}()

	select {
	case err := <-serveErr:
		return err
	case <-ctx.Done():
	}

	shutdownCtx, cancel := context.WithTimeout(context.Background(), shutdownTimeout)
	defer cancel()
	if err := server.Shutdown(shutdownCtx); err != nil {
		return err
	}
	if err := <-serveErr; !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}
