//go:build integration

package cache

import (
	"context"
	"os"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

// TestRedis_RoundTrip talks to the Redis given by TEST_REDIS_ADDR (e.g. 127.0.0.1:6379).
// Run with: TEST_REDIS_ADDR=127.0.0.1:6379 go test -tags integration ./pkg/cache/
func TestRedis_RoundTrip(t *testing.T) {
	addr := os.Getenv("TEST_REDIS_ADDR")
	if addr == "" {
		t.Skip("TEST_REDIS_ADDR is not set")
	}
	ctx := context.Background()
	c, err := NewRedis(ctx, RedisConfig{Addr: addr})
	require.NoError(t, err)
	t.Cleanup(func() { _ = c.Close() })

	key := "go-forge:test:" + t.Name()
	require.NoError(t, c.Set(ctx, key, []byte("v"), time.Minute))
	v, ok, err := c.Get(ctx, key)
	require.NoError(t, err)
	require.True(t, ok)
	require.Equal(t, []byte("v"), v)
	require.NoError(t, c.Delete(ctx, key))
}
