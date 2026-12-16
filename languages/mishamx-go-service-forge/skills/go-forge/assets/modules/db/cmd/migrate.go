package cmd

import (
	"time"

	"github.com/spf13/cobra"
	"github.com/spf13/viper"

	"{{MODULE}}/internal/config"
	"{{MODULE}}/pkg/database"
)

// migrateCmd applies or rolls back SQL migrations from the migrations directory.
// It retries the database connection, so it can run as an init container or a
// Kubernetes Job before the service itself starts.
var migrateCmd = &cobra.Command{
	Use:   "migrate [down [N]]",
	Short: "Apply pending database migrations (or roll back the last N with `migrate down N`)",
	Long: `Apply all pending migrations:
  {{BINARY}} migrate

Roll back the last migration, or the last N:
  {{BINARY}} migrate down
  {{BINARY}} migrate down 3

Connection settings come from {{PREFIX}}_DB_* variables or config.yaml (db.*).`,
	Args: cobra.MaximumNArgs(2),
	RunE: func(cmd *cobra.Command, args []string) error {
		dsn, err := config.DB().DSN()
		if err != nil {
			return err
		}
		return database.Migrate(cmd.Context(), dsn, config.Migrate(), args)
	},
}

func init() {
	rootCmd.AddCommand(migrateCmd)

	migrateCmd.Flags().String("dir", "./migrations", "directory with *.sql migrations")
	migrateCmd.Flags().Int("max-attempts", 10, "connection attempts before giving up")
	migrateCmd.Flags().Duration("delay", time.Second, "pause between connection attempts")

	// Flags override env and config; unchanged flags fall through to them.
	cobra.CheckErr(viper.BindPFlag("migrate.dir", migrateCmd.Flags().Lookup("dir")))
	cobra.CheckErr(viper.BindPFlag("migrate.max_attempts", migrateCmd.Flags().Lookup("max-attempts")))
	cobra.CheckErr(viper.BindPFlag("migrate.delay", migrateCmd.Flags().Lookup("delay")))
}
