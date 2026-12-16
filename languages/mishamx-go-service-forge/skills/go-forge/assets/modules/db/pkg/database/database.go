// Package database opens PostgreSQL connection pools (pgx) and runs SQL migrations
// (sql-migrate). It is configured with plain structs and knows nothing about viper,
// so it can be moved to a shared library unchanged.
package database

import (
	"context"
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"
)

// Config describes a PostgreSQL connection.
type Config struct {
	Host            string
	Port            string
	Name            string
	User            string
	Password        string
	MaxConns        int32
	MaxConnLifetime time.Duration
	SSL             SSLConfig
}

// SSLConfig describes TLS settings of the connection.
//
//	disable      plain connection
//	require      TLS without verification
//	verify-ca    TLS, server certificate signed by RootCA
//	verify-full  TLS, certificate and hostname verified; ClientCert/ClientKey enable mutual TLS
type SSLConfig struct {
	Mode       string
	RootCA     string
	ClientCert string
	ClientKey  string
}

// DSN builds a libpq-style connection string and validates the SSL settings.
func (c Config) DSN() (string, error) {
	if c.Host == "" || c.Name == "" || c.User == "" {
		return "", errors.New("database: host, name and user are required")
	}
	port := c.Port
	if port == "" {
		port = "5432"
	}
	mode := c.SSL.Mode
	if mode == "" {
		mode = "disable"
	}

	parts := []string{
		"host=" + quote(c.Host),
		"port=" + quote(port),
		"dbname=" + quote(c.Name),
		"user=" + quote(c.User),
		"password=" + quote(c.Password),
		"sslmode=" + quote(mode),
	}

	switch mode {
	case "disable", "require":
	case "verify-ca", "verify-full":
		if c.SSL.RootCA == "" {
			return "", fmt.Errorf("database: sslmode %s requires a root CA certificate", mode)
		}
		parts = append(parts, "sslrootcert="+quote(c.SSL.RootCA))
		if (c.SSL.ClientCert == "") != (c.SSL.ClientKey == "") {
			return "", errors.New("database: client certificate and key must be set together")
		}
		if c.SSL.ClientCert != "" {
			parts = append(parts, "sslcert="+quote(c.SSL.ClientCert), "sslkey="+quote(c.SSL.ClientKey))
		}
	default:
		return "", fmt.Errorf("database: unknown sslmode %q", mode)
	}
	return strings.Join(parts, " "), nil
}

// Redacted returns the DSN with the password masked, safe for logs.
func (c Config) Redacted() string {
	c.Password = "****"
	dsn, err := c.DSN()
	if err != nil {
		return "<invalid config: " + err.Error() + ">"
	}
	return dsn
}

// PoolOptions tunes the connection pool; zero values keep pgx defaults.
type PoolOptions struct {
	MaxConns        int32
	MaxConnLifetime time.Duration
}

// Connect opens a connection pool from cfg and verifies it with a ping.
func Connect(ctx context.Context, cfg Config) (*pgxpool.Pool, error) {
	dsn, err := cfg.DSN()
	if err != nil {
		return nil, err
	}
	return ConnectDSN(ctx, dsn, PoolOptions{MaxConns: cfg.MaxConns, MaxConnLifetime: cfg.MaxConnLifetime})
}

// ConnectDSN opens a connection pool from a ready DSN (integration tests, tooling).
// Custom type registration for every connection lives here so both entry points share it.
func ConnectDSN(ctx context.Context, dsn string, opts PoolOptions) (*pgxpool.Pool, error) {
	pc, err := pgxpool.ParseConfig(dsn)
	if err != nil {
		return nil, fmt.Errorf("database: parse config: %w", err)
	}
	if opts.MaxConns > 0 {
		pc.MaxConns = opts.MaxConns
	}
	if opts.MaxConnLifetime > 0 {
		pc.MaxConnLifetime = opts.MaxConnLifetime
	}
	// Register custom types here if needed, e.g. shopspring/decimal:
	// pc.AfterConnect = func(_ context.Context, conn *pgx.Conn) error { pgxdecimal.Register(conn.TypeMap()); return nil }

	pool, err := pgxpool.NewWithConfig(ctx, pc)
	if err != nil {
		return nil, fmt.Errorf("database: open pool: %w", err)
	}
	if err := pool.Ping(ctx); err != nil {
		pool.Close()
		return nil, fmt.Errorf("database: ping: %w", err)
	}
	return pool, nil
}

// quote wraps a DSN value in single quotes, escaping backslashes and quotes.
func quote(v string) string {
	v = strings.ReplaceAll(v, `\`, `\\`)
	v = strings.ReplaceAll(v, `'`, `\'`)
	return "'" + v + "'"
}
