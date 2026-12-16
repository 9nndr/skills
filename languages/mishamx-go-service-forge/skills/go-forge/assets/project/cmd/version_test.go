package cmd

import (
	"bytes"
	"testing"

	"github.com/stretchr/testify/require"
)

// TestVersionCmd runs `{{BINARY}} version` in-process and checks the output format.
func TestVersionCmd(t *testing.T) {
	var out bytes.Buffer
	rootCmd.SetOut(&out)
	rootCmd.SetArgs([]string{"version"})
	require.NoError(t, rootCmd.Execute())
	require.Contains(t, out.String(), "{{BINARY}} dev (commit none, go")
}
