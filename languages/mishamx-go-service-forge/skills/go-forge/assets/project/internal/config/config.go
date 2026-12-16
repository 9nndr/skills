{{#if db cache http grpc kafka}}
// Package config maps viper keys to typed configuration structs of the packages
// under pkg/ and internal/. It is the only place that knows both the key names
// (see config.yaml) and the struct layouts; pkg/* never read viper directly.
package config

import (
{{#if kafka}}
	"strings"
{{/if}}

	"github.com/spf13/viper"
{{#if db}}

	"{{MODULE}}/pkg/database"
{{/if}}
{{#if cache}}
	"{{MODULE}}/pkg/cache"
{{/if}}
{{#if http}}
	httpserver "{{MODULE}}/internal/server/http"
{{/if}}
{{#if grpc}}
	grpcserver "{{MODULE}}/internal/server/grpc"
{{/if}}
{{#if kafka}}
	"{{MODULE}}/internal/consumer"
{{/if}}
)
{{#if db}}

// DB returns the PostgreSQL connection settings (keys db.*).
func DB() database.Config {
	return database.Config{
		Host:            viper.GetString("db.host"),
		Port:            viper.GetString("db.port"),
		Name:            viper.GetString("db.name"),
		User:            viper.GetString("db.user"),
		Password:        viper.GetString("db.password"),
		MaxConns:        viper.GetInt32("db.max_connections"),
		MaxConnLifetime: viper.GetDuration("db.max_lifetime"),
		SSL: database.SSLConfig{
			Mode:       viper.GetString("db.ssl.mode"),
			RootCA:     viper.GetString("db.ssl.root_ca"),
			ClientCert: viper.GetString("db.ssl.client_crt"),
			ClientKey:  viper.GetString("db.ssl.client_key"),
		},
	}
}

// Migrate returns the migration runner settings (keys migrate.*).
func Migrate() database.MigrateOptions {
	return database.MigrateOptions{
		Dir:         viper.GetString("migrate.dir"),
		MaxAttempts: viper.GetInt("migrate.max_attempts"),
		Delay:       viper.GetDuration("migrate.delay"),
	}
}
{{/if}}
{{#if cache}}

// Cache returns the cache settings (keys cache.*).
func Cache() cache.Config {
	return cache.Config{
		Type: viper.GetString("cache.type"),
		Redis: cache.RedisConfig{
			Addr:     viper.GetString("cache.redis.addr"),
			Password: viper.GetString("cache.redis.password"),
			DB:       viper.GetInt("cache.redis.db"),
		},
		InMemory: cache.InMemoryConfig{
			DefaultExpiration: viper.GetDuration("cache.inmemory.default_expiration"),
			CleanupInterval:   viper.GetDuration("cache.inmemory.cleanup_interval"),
		},
	}
}
{{/if}}
{{#if http}}

// HTTP returns the HTTP server settings (keys http.*).
func HTTP() httpserver.Config {
	return httpserver.Config{
		Addr:            viper.GetString("http.addr"),
		ReadTimeout:     viper.GetDuration("http.read_timeout"),
		WriteTimeout:    viper.GetDuration("http.write_timeout"),
		ShutdownTimeout: viper.GetDuration("http.shutdown_timeout"),
	}
}
{{/if}}
{{#if grpc}}

// GRPC returns the gRPC server settings (keys grpc.*).
func GRPC() grpcserver.Config {
	return grpcserver.Config{Addr: viper.GetString("grpc.addr")}
}
{{/if}}
{{#if kafka}}

// Kafka returns the consumer settings (keys kafka.*).
func Kafka() consumer.Config {
	return consumer.Config{
		Brokers: splitCSV(viper.GetString("kafka.brokers")),
		GroupID: viper.GetString("kafka.group_id"),
		Topics:  splitCSV(viper.GetString("kafka.topics")),
	}
}

// splitCSV splits a comma-separated value, trimming spaces and dropping empty items,
// so KAFKA_TOPICS="a, b,,c" → [a b c].
func splitCSV(s string) []string {
	var out []string
	for _, p := range strings.Split(s, ",") {
		if p = strings.TrimSpace(p); p != "" {
			out = append(out, p)
		}
	}
	return out
}
{{/if}}
{{/if}}
