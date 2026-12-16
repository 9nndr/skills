package database

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"strconv"
	"time"

	"github.com/jackc/pgx/v5/pgconn"
	_ "github.com/jackc/pgx/v5/stdlib" // database/sql driver "pgx" used by sql-migrate
	migrate "github.com/rubenv/sql-migrate"
	"github.com/sirupsen/logrus"
)

// MigrateOptions controls Migrate.
type MigrateOptions struct {
	Dir         string        // directory with *.sql files
	MaxAttempts int           // connection attempts before giving up (default 1)
	Delay       time.Duration // pause between attempts
	Table       string        // bookkeeping table; empty = sql-migrate default (gorp_migrations)
}

// Migrate applies all pending migrations from opts.Dir, or rolls back when
// args is ["down"] (one migration) or ["down", "N"] (N migrations).
//
// The connection is retried up to MaxAttempts times, which lets the command run
// before the database is reachable (init containers, docker-compose). Errors that
// cannot be fixed by waiting (bad password, unknown database) stop retries immediately.
func Migrate(ctx context.Context, dsn string, opts MigrateOptions, args []string) error {
	direction, limit, err := parseArgs(args)
	if err != nil {
		return err
	}

	db, err := openWithRetry(ctx, dsn, opts.MaxAttempts, opts.Delay)
	if err != nil {
		return err
	}
	defer func() {
		if cerr := db.Close(); cerr != nil {
			logrus.WithError(cerr).Warn("migrate: close database")
		}
	}()

	src := &migrate.FileMigrationSource{Dir: opts.Dir}
	set := migrate.MigrationSet{TableName: opts.Table}
	n, err := set.ExecMaxContext(ctx, db, "postgres", src, direction, limit)
	if err != nil {
		return fmt.Errorf("migrate: %w", err)
	}
	if direction == migrate.Down {
		logrus.Infof("migrate: rolled back %d migration(s)", n)
	} else {
		logrus.Infof("migrate: applied %d migration(s)", n)
	}
	return nil
}

// parseArgs turns command arguments into a direction and a limit (0 = unlimited).
func parseArgs(args []string) (migrate.MigrationDirection, int, error) {
	if len(args) == 0 {
		return migrate.Up, 0, nil
	}
	if args[0] != "down" {
		return 0, 0, fmt.Errorf("migrate: unknown argument %q (expected: down [N])", args[0])
	}
	n := 1
	if len(args) > 1 {
		v, err := strconv.Atoi(args[1])
		if err != nil || v < 1 {
			return 0, 0, fmt.Errorf("migrate: N must be a positive integer, got %q", args[1])
		}
		n = v
	}
	return migrate.Down, n, nil
}

// openWithRetry opens a database/sql handle and pings it, retrying transient failures.
func openWithRetry(ctx context.Context, dsn string, maxAttempts int, delay time.Duration) (*sql.DB, error) {
	if maxAttempts < 1 {
		maxAttempts = 1
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		return nil, fmt.Errorf("migrate: open: %w", err)
	}
	for attempt := 1; ; attempt++ {
		err = db.PingContext(ctx)
		if err == nil {
			return db, nil
		}
		if isPermanent(err) || attempt >= maxAttempts {
			_ = db.Close()
			return nil, fmt.Errorf("migrate: connect after %d attempt(s): %w", attempt, err)
		}
		logrus.WithError(err).Warnf("migrate: attempt %d/%d failed, retrying in %s", attempt, maxAttempts, delay)
		select {
		case <-ctx.Done():
			_ = db.Close()
			return nil, ctx.Err()
		case <-time.After(delay):
		}
	}
}

// isPermanent reports errors that retrying cannot fix: wrong credentials or a
// database that does not exist (SQLSTATE classes 28 and 3D).
func isPermanent(err error) bool {
	var pgErr *pgconn.PgError
	if errors.As(err, &pgErr) {
		switch pgErr.Code {
		case "28000", "28P01", "3D000":
			return true
		}
	}
	return false
}
