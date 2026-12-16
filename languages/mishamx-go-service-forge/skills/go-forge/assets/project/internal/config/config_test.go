{{#if db cache http grpc kafka}}
package config

import (
	"testing"

	"github.com/spf13/viper"
	"github.com/stretchr/testify/require"
)
{{#if db}}

// TestDB checks the mapping of db.* keys.
func TestDB(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	viper.Set("db.host", "pg")
	viper.Set("db.max_connections", 7)
	viper.Set("db.ssl.mode", "verify-ca")

	cfg := DB()
	require.Equal(t, "pg", cfg.Host)
	require.EqualValues(t, 7, cfg.MaxConns)
	require.Equal(t, "verify-ca", cfg.SSL.Mode)
}
{{/if}}
{{#if cache}}

// TestCache checks the mapping of cache.* keys.
func TestCache(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	viper.Set("cache.type", "redis")
	viper.Set("cache.redis.addr", "r:6379")

	cfg := Cache()
	require.Equal(t, "redis", cfg.Type)
	require.Equal(t, "r:6379", cfg.Redis.Addr)
}
{{/if}}
{{#if http}}

// TestHTTP checks the mapping of http.* keys.
func TestHTTP(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	viper.Set("http.addr", ":1234")
	require.Equal(t, ":1234", HTTP().Addr)
}
{{/if}}
{{#if grpc}}

// TestGRPC checks the mapping of grpc.* keys.
func TestGRPC(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	viper.Set("grpc.addr", ":4321")
	require.Equal(t, ":4321", GRPC().Addr)
}
{{/if}}
{{#if kafka}}

// TestKafka checks CSV parsing of brokers and topics.
func TestKafka(t *testing.T) {
	viper.Reset()
	t.Cleanup(viper.Reset)
	viper.Set("kafka.brokers", "a:9092, b:9092,,")
	viper.Set("kafka.topics", "")

	cfg := Kafka()
	require.Equal(t, []string{"a:9092", "b:9092"}, cfg.Brokers)
	require.Empty(t, cfg.Topics)
}
{{/if}}
{{/if}}
