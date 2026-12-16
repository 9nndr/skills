package cmd

import (
	"bytes"
	"testing"

	"github.com/stretchr/testify/require"
)

// TestExampleCmd runs the command in-process and checks its output.
func TestExampleCmd(t *testing.T) {
	var out bytes.Buffer
	rootCmd.SetOut(&out)
	rootCmd.SetArgs([]string{"example", "go", "--shout"})
	require.NoError(t, rootCmd.Execute())
	require.Equal(t, "hello, go!!!\n", out.String())
}
