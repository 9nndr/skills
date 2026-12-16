package config

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/spf13/viper"
	"github.com/stretchr/testify/require"
)

// TestRead_FileAndEnvOverride checks that values come from the file and that an
// environment variable with the prefix overrides them.
func TestRead_FileAndEnvOverride(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)

	dir := t.TempDir()
	file := filepath.Join(dir, "config.yaml")
	require.NoError(t, os.WriteFile(file, []byte("log:\n  level: debug\n  format: text\n"), 0o600))

	t.Setenv("TST_LOG_FORMAT", "json")

	require.NoError(t, Read("TST", file))
	require.Equal(t, "debug", viper.GetString("log.level"))
	require.Equal(t, "json", viper.GetString("log.format"))
}

// TestRead_MissingFileIsNotAnError checks that a service can run on env vars alone.
func TestRead_MissingFileIsNotAnError(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)

	t.Chdir(t.TempDir()) // restored automatically when the test ends
	t.Setenv("HOME", t.TempDir())
	t.Setenv("TST_LOG_LEVEL", "warn")

	require.NoError(t, Read("TST", ""))
	require.Equal(t, "warn", viper.GetString("log.level"))
}

// TestRead_ExplicitMissingFileFails checks that a wrong --config path is reported.
func TestRead_ExplicitMissingFileFails(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	require.Error(t, Read("TST", filepath.Join(t.TempDir(), "nope.yaml")))
}

// TestRead_EmptyPrefixFails guards the "every service has its own prefix" rule.
func TestRead_EmptyPrefixFails(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	require.Error(t, Read("", ""))
}
