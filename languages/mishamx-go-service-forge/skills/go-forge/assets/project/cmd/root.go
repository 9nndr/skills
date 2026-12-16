// Package cmd contains the Cobra commands of {{BINARY}}. Every way to run the binary
// (server, worker, migrations, tooling) is a subcommand here, so one container image
// can be started in any role by changing only the command.
package cmd

import (
	"os"

	"github.com/sirupsen/logrus"
	"github.com/spf13/cobra"
	"github.com/spf13/viper"

	"{{MODULE}}/pkg/config"
)

// envPrefix is the prefix of every environment variable read by this service.
// Keys from config.yaml map to variables as {{PREFIX}}_<KEY> with dots replaced by
// underscores: log.level → {{PREFIX}}_LOG_LEVEL. The prefix must be unique per service.
const envPrefix = "{{PREFIX}}"

// cfgFile is an optional explicit config path passed with --config.
var cfgFile string

// rootCmd is the base command; it only wires global flags and configuration.
var rootCmd = &cobra.Command{
	Use:           "{{BINARY}}",
	Short:         "{{BINARY}}",
	SilenceUsage:  true,
	SilenceErrors: true,
}

// Execute runs the root command and exits with a non-zero code on error.
func Execute() {
	if err := rootCmd.Execute(); err != nil {
		logrus.Error(err)
		os.Exit(1)
	}
}

func init() {
	cobra.OnInitialize(initConfig)
	rootCmd.PersistentFlags().StringVar(&cfgFile, "config", "", "config file (default: ./config.yaml, then $HOME/config.yaml)")
}

// initConfig loads configuration and configures the logger. It runs before any command.
func initConfig() {
	if err := config.Read(envPrefix, cfgFile); err != nil {
		logrus.Fatalf("failed to read config: %v", err)
	}
	setupLogger()
}

// setupLogger applies log.level and log.format from the configuration.
// Format "text" is the default for local runs; set {{PREFIX}}_LOG_FORMAT=json on servers
// so a log collector can parse one JSON object per line.
func setupLogger() {
	level, err := logrus.ParseLevel(viper.GetString("log.level"))
	if err != nil {
		logrus.Warnf("invalid log.level %q, falling back to info", viper.GetString("log.level"))
		level = logrus.InfoLevel
	}
	logrus.SetLevel(level)

	switch viper.GetString("log.format") {
	case "json":
		logrus.SetFormatter(&logrus.JSONFormatter{})
	default:
		logrus.SetFormatter(&logrus.TextFormatter{FullTimestamp: true})
	}
	logrus.SetOutput(os.Stdout)
}
