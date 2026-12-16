package cmd

import (
{{#unless kafka}}
	"context"
{{/if}}
	"os"
	"os/signal"
	"syscall"
{{#unless kafka}}
	"time"
{{/if}}

	"github.com/sirupsen/logrus"
	"github.com/spf13/cobra"
{{#unless kafka}}
	"github.com/spf13/viper"
{{/if}}
{{#if db cache kafka}}

	"{{MODULE}}/internal/config"
{{/if}}
{{#if db}}
	"{{MODULE}}/pkg/database"
{{/if}}
{{#if cache}}
	"{{MODULE}}/pkg/cache"
{{/if}}
{{#if kafka}}
	"{{MODULE}}/internal/consumer"
	"{{MODULE}}/internal/handlers"
{{/if}}
)

// workerCmd runs background processing (a Kafka consumer group or a periodic job loop).
// Workers are separate processes from the API, so they scale and restart independently.
var workerCmd = &cobra.Command{
	Use:   "worker",
	Short: "Run the {{BINARY}} background worker",
	RunE:  runWorker,
}

func init() {
	rootCmd.AddCommand(workerCmd)
}

// runWorker wires dependencies and processes work until SIGINT/SIGTERM.
func runWorker(cmd *cobra.Command, _ []string) error {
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

	// Build repositories and services here and pass them to the handler.
	logrus.Info("{{BINARY}} worker: started")
{{#if kafka}}
	err = consumer.Run(ctx, config.Kafka(), handlers.NewKafka().Handle)
	logrus.Info("{{BINARY}} worker: stopped")
	return err
}
{{else}}
	ticker := time.NewTicker(viper.GetDuration("worker.interval"))
	defer ticker.Stop()
	for {
		if err := tick(ctx); err != nil {
			logrus.WithError(err).Error("worker: iteration failed")
		}
		select {
		case <-ctx.Done():
			logrus.Info("{{BINARY}} worker: stopped")
			return nil
		case <-ticker.C:
		}
	}
}

// tick is one iteration of the worker loop. Keep it short and idempotent; long jobs
// should check ctx.Done() so shutdown stays fast.
func tick(_ context.Context) error {
	logrus.Debug("worker: tick")
	return nil
}
{{/if}}
