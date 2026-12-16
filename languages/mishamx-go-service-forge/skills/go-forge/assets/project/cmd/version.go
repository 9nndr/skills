package cmd

import (
	"fmt"
	"runtime"

	"github.com/spf13/cobra"
)

// Build information. Injected at build time via -ldflags (see Makefile and Dockerfile):
//
//	-X {{MODULE}}/cmd.version=v1.2.3 -X {{MODULE}}/cmd.commit=abc1234
var (
	version = "dev"
	commit  = "none"
)

// versionCmd prints build information; useful for health dashboards and bug reports.
var versionCmd = &cobra.Command{
	Use:   "version",
	Short: "Print build information",
	Run: func(cmd *cobra.Command, _ []string) {
		fmt.Fprintf(cmd.OutOrStdout(), "{{BINARY}} %s (commit %s, %s)\n", version, commit, runtime.Version())
	},
}

func init() {
	rootCmd.AddCommand(versionCmd)
}
