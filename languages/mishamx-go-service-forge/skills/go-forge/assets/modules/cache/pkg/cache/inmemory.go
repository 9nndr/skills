package cache

import (
	"context"
	"time"

	gocache "github.com/patrickmn/go-cache"
)

// InMemory is a process-local cache backed by patrickmn/go-cache.
type InMemory struct {
	c *gocache.Cache
}

// NewInMemory creates an in-memory cache. Zero durations fall back to 5m / 10m.
func NewInMemory(cfg InMemoryConfig) *InMemory {
	exp, cleanup := cfg.DefaultExpiration, cfg.CleanupInterval
	if exp <= 0 {
		exp = 5 * time.Minute
	}
	if cleanup <= 0 {
		cleanup = 10 * time.Minute
	}
	return &InMemory{c: gocache.New(exp, cleanup)}
}

// Get implements Cache.
func (m *InMemory) Get(_ context.Context, key string) ([]byte, bool, error) {
	v, ok := m.c.Get(key)
	if !ok {
		return nil, false, nil
	}
	b, _ := v.([]byte)
	return b, true, nil
}

// Set implements Cache. A copy of value is stored so callers may reuse their buffer.
func (m *InMemory) Set(_ context.Context, key string, value []byte, ttl time.Duration) error {
	cp := make([]byte, len(value))
	copy(cp, value)
	if ttl <= 0 {
		ttl = gocache.DefaultExpiration
	}
	m.c.Set(key, cp, ttl)
	return nil
}

// Delete implements Cache.
func (m *InMemory) Delete(_ context.Context, key string) error {
	m.c.Delete(key)
	return nil
}

// Close implements Cache; it drops all entries.
func (m *InMemory) Close() error {
	m.c.Flush()
	return nil
}
