// Package config loads application configuration into the global viper instance.
//
// Lookup order for the config file (first match wins):
//  1. the explicit path passed by the caller (the --config flag);
//  2. ./config.yaml;
//  3. $HOME/config.yaml.
//
// A missing file is not an error: every key then comes from environment variables
// or stays at the zero value. Every key can always be overridden by an environment
// variable named <PREFIX>_<KEY>, where dots in the key are replaced by underscores:
// with prefix "SVC", db.host → SVC_DB_HOST.
//
// This package deliberately knows nothing about the application's keys. Typed
// accessors that turn viper keys into config structs live in internal/config.
package config

import (
	"errors"
	"fmt"
	"os"
	"strings"

	"github.com/spf13/viper"
)

// Read configures the global viper: environment prefix, key replacer, and config file.
// prefix must be a short uppercase identifier unique to the service. file may be empty.
func Read(prefix, file string) error {
	if prefix == "" {
		return errors.New("config: environment prefix must not be empty")
	}

	viper.SetEnvPrefix(prefix)
	viper.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	viper.AutomaticEnv()

	if file != "" {
		viper.SetConfigFile(file)
		if err := viper.ReadInConfig(); err != nil {
			return fmt.Errorf("config: read %s: %w", file, err)
		}
		return nil
	}

	viper.SetConfigName("config")
	viper.SetConfigType("yaml")
	viper.AddConfigPath(".")
	if home, err := os.UserHomeDir(); err == nil {
		viper.AddConfigPath(home)
	}

	err := viper.ReadInConfig()
	var notFound viper.ConfigFileNotFoundError
	if errors.As(err, &notFound) {
		return nil
	}
	if err != nil {
		return fmt.Errorf("config: %w", err)
	}
	return nil
}
