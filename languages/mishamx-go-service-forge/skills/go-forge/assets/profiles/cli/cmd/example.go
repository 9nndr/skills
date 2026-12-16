package cmd

import (
	"fmt"

	"github.com/spf13/cobra"
)

// exampleCmd shows the shape of a CLI subcommand with flags. Rename it or delete it;
// each real command gets its own file in cmd/.
var exampleCmd = &cobra.Command{
	Use:   "example [name]",
	Short: "Example subcommand — replace with real functionality",
	Args:  cobra.MaximumNArgs(1),
	RunE: func(cmd *cobra.Command, args []string) error {
		name := "world"
		if len(args) == 1 {
			name = args[0]
		}
		shout, err := cmd.Flags().GetBool("shout")
		if err != nil {
			return err
		}
		msg := "hello, " + name
		if shout {
			msg = fmt.Sprintf("%s!!!", msg)
		}
		_, err = fmt.Fprintln(cmd.OutOrStdout(), msg)
		return err
	},
}

func init() {
	rootCmd.AddCommand(exampleCmd)
	exampleCmd.Flags().Bool("shout", false, "add emphasis")
}
