package cache

import (
	"context"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

// TestInMemory_SetGetDelete checks the basic contract of the in-memory driver.
func TestInMemory_SetGetDelete(t *testing.T) {
	ctx := context.Background()
	c := NewInMemory(InMemoryConfig{})
	t.Cleanup(func() { _ = c.Close() })

	_, ok, err := c.Get(ctx, "k")
	require.NoError(t, err)
	require.False(t, ok)

	buf := []byte("v1")
	require.NoError(t, c.Set(ctx, "k", buf, 0))
	buf[0] = 'X' // the cache must hold its own copy

	v, ok, err := c.Get(ctx, "k")
	require.NoError(t, err)
	require.True(t, ok)
	require.Equal(t, []byte("v1"), v)

	require.NoError(t, c.Delete(ctx, "k"))
	_, ok, _ = c.Get(ctx, "k")
	require.False(t, ok)
}

// TestInMemory_TTL checks that entries expire.
func TestInMemory_TTL(t *testing.T) {
	ctx := context.Background()
	c := NewInMemory(InMemoryConfig{DefaultExpiration: time.Hour, CleanupInterval: time.Hour})
	require.NoError(t, c.Set(ctx, "k", []byte("v"), 20*time.Millisecond))
	time.Sleep(50 * time.Millisecond)
	_, ok, err := c.Get(ctx, "k")
	require.NoError(t, err)
	require.False(t, ok)
}

// TestNew checks driver selection.
func TestNew(t *testing.T) {
	ctx := context.Background()

	c, err := New(ctx, Config{})
	require.NoError(t, err)
	require.IsType(t, &InMemory{}, c)

	_, err = New(ctx, Config{Type: "memcached"})
	require.ErrorIs(t, err, ErrUnknownDriver)
}
