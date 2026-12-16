package database

import (
	"testing"

	"github.com/jackc/pgx/v5/pgconn"
	"github.com/stretchr/testify/require"
	migrate "github.com/rubenv/sql-migrate"
)

func baseConfig() Config {
	return Config{Host: "localhost", Port: "5432", Name: "app", User: "app", Password: "s3cr'et"}
}

// TestConfig_DSN_Disable checks the plain DSN and value quoting.
func TestConfig_DSN_Disable(t *testing.T) {
	dsn, err := baseConfig().DSN()
	require.NoError(t, err)
	require.Equal(t, `host='localhost' port='5432' dbname='app' user='app' password='s3cr\'et' sslmode='disable'`, dsn)
}

// TestConfig_DSN_VerifyCA checks that verify-ca needs a root CA and emits sslrootcert.
func TestConfig_DSN_VerifyCA(t *testing.T) {
	cfg := baseConfig()
	cfg.SSL.Mode = "verify-ca"
	_, err := cfg.DSN()
	require.Error(t, err)

	cfg.SSL.RootCA = "/certs/ca.crt"
	dsn, err := cfg.DSN()
	require.NoError(t, err)
	require.Contains(t, dsn, "sslmode='verify-ca'")
	require.Contains(t, dsn, "sslrootcert='/certs/ca.crt'")
	require.NotContains(t, dsn, "sslcert=")
}

// TestConfig_DSN_MutualTLS checks that client cert and key go together.
func TestConfig_DSN_MutualTLS(t *testing.T) {
	cfg := baseConfig()
	cfg.SSL = SSLConfig{Mode: "verify-full", RootCA: "/ca.crt", ClientCert: "/c.crt"}
	_, err := cfg.DSN()
	require.Error(t, err, "cert without key must fail")

	cfg.SSL.ClientKey = "/c.key"
	dsn, err := cfg.DSN()
	require.NoError(t, err)
	require.Contains(t, dsn, "sslcert='/c.crt' sslkey='/c.key'")
}

// TestConfig_DSN_Validation checks required fields and unknown modes.
func TestConfig_DSN_Validation(t *testing.T) {
	_, err := Config{}.DSN()
	require.Error(t, err)

	cfg := baseConfig()
	cfg.SSL.Mode = "maybe"
	_, err = cfg.DSN()
	require.Error(t, err)
}

// TestConfig_Redacted checks that the password never reaches logs.
func TestConfig_Redacted(t *testing.T) {
	r := baseConfig().Redacted()
	require.NotContains(t, r, "s3cr")
	require.Contains(t, r, "password='****'")
}

// TestParseArgs checks the migrate command argument grammar.
func TestParseArgs(t *testing.T) {
	dir, n, err := parseArgs(nil)
	require.NoError(t, err)
	require.Equal(t, migrate.Up, dir)
	require.Equal(t, 0, n)

	dir, n, err = parseArgs([]string{"down"})
	require.NoError(t, err)
	require.Equal(t, migrate.Down, dir)
	require.Equal(t, 1, n)

	_, n, err = parseArgs([]string{"down", "3"})
	require.NoError(t, err)
	require.Equal(t, 3, n)

	_, _, err = parseArgs([]string{"down", "0"})
	require.Error(t, err)
	_, _, err = parseArgs([]string{"up"})
	require.Error(t, err)
}

// TestIsPermanent checks that auth and missing-database errors stop retries.
func TestIsPermanent(t *testing.T) {
	require.True(t, isPermanent(&pgconn.PgError{Code: "28P01"}))
	require.True(t, isPermanent(&pgconn.PgError{Code: "3D000"}))
	require.False(t, isPermanent(&pgconn.PgError{Code: "57P03"}), "cannot_connect_now is transient")
	require.False(t, isPermanent(nil))
}
