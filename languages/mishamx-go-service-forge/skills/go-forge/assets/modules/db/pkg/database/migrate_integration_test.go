//go:build integration

package database

import (
	"context"
	"database/sql"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

// TestMigrate_UpAndDown runs a real migration cycle against the database given by
// TEST_DB_DSN (e.g. "host=localhost dbname=app_test user=app password=app sslmode=disable").
// It uses its own bookkeeping table so it never interferes with the project's real
// migrations in the same database.
// Run with: TEST_DB_DSN=... go test -tags integration ./pkg/database/
func TestMigrate_UpAndDown(t *testing.T) {
	dsn := os.Getenv("TEST_DB_DSN")
	if dsn == "" {
		t.Skip("TEST_DB_DSN is not set")
	}
	const table = "go_forge_test_migrations"
	t.Cleanup(func() {
		db, err := sql.Open("pgx", dsn)
		if err == nil {
			_, _ = db.Exec("DROP TABLE IF EXISTS " + table)
			_ = db.Close()
		}
	})

	dir := t.TempDir()
	require.NoError(t, os.WriteFile(filepath.Join(dir, "1_create.sql"), []byte(
		"-- +migrate Up\nCREATE TABLE IF NOT EXISTS go_forge_it (id INT PRIMARY KEY);\n-- +migrate Down\nDROP TABLE IF EXISTS go_forge_it;\n"), 0o600))

	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	opts := MigrateOptions{Dir: dir, MaxAttempts: 3, Delay: time.Second, Table: table}

	require.NoError(t, Migrate(ctx, dsn, opts, nil))
	require.NoError(t, Migrate(ctx, dsn, opts, []string{"down", "1"}))
}
