package cmd

import (
{{#if http}}
	"net/http"
{{/if}}
	"os"
	"os/signal"
	"syscall"

	"github.com/sirupsen/logrus"
	"github.com/spf13/cobra"
	"golang.org/x/sync/errgroup"

	"{{MODULE}}/internal/config"
{{#if db}}
	"{{MODULE}}/pkg/database"
{{/if}}
{{#if cache}}
	"{{MODULE}}/pkg/cache"
{{/if}}
{{#if http}}
	httpserver "{{MODULE}}/internal/server/http"
{{/if}}
{{#if grpc}}
	grpcserver "{{MODULE}}/internal/server/grpc"
{{/if}}
)

// serveCmd starts the long-running server. It is the default command of the container image.
var serveCmd = &cobra.Command{
	Use:   "serve",
	Short: "Run the {{BINARY}} server",
	RunE:  runServe,
}

func init() {
	rootCmd.AddCommand(serveCmd)
}

// runServe wires dependencies, starts every listener and blocks until SIGINT/SIGTERM.
// All servers share one errgroup: the first failure cancels the others, and a signal
// cancels all of them, so the process always exits cleanly.
func runServe(cmd *cobra.Command, _ []string) error {
	ctx, stop := signal.NotifyContext(cmd.Context(), os.Interrupt, syscall.SIGTERM)
	defer stop()
{{#if db}}

	pool, err := database.Connect(ctx, config.DB())
	if err != nil {
		return err
	}
	defer pool.Close()
	logrus.Info("database: connected")
{{/if}}
{{#if cache}}

	store, err := cache.New(ctx, config.Cache())
	if err != nil {
		return err
	}
	defer func() { _ = store.Close() }()
{{/if}}

	// Build repositories, services and handlers here (internal/repository, internal/service,
	// internal/handlers) and pass them to the servers below.

	g, ctx := errgroup.WithContext(ctx)
{{#if http}}

	mux := http.NewServeMux()
	// mux.Handle("GET /api/v1/items", itemsHandler)
	httpSrv := httpserver.New(config.HTTP(), mux)
{{#if db}}
	httpSrv.SetReady(pool.Ping)
{{/if}}
	g.Go(func() error { return httpSrv.Run(ctx) })
{{/if}}
{{#if grpc}}

	grpcSrv := grpcserver.New(config.GRPC())
	// pb.RegisterItemsServer(grpcSrv.Server(), itemsHandler)
	g.Go(func() error { return grpcSrv.Run(ctx) })
{{/if}}

	logrus.Info("{{BINARY}}: started")
	if err := g.Wait(); err != nil {
		return err
	}
	logrus.Info("{{BINARY}}: stopped")
	return nil
}
