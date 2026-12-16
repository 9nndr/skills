// Package cache is a small key/value cache with interchangeable drivers:
// in-memory (single process, tests, local runs) and Redis (shared between replicas).
// Values are opaque bytes; encode structs with encoding/json or protobuf at the call site.
package cache

import (
	"context"
	"errors"
	"fmt"
	"time"
)

// Cache is the driver-independent interface used by the application.
type Cache interface {
	// Get returns the value and true, or nil and false when the key is missing or expired.
	Get(ctx context.Context, key string) ([]byte, bool, error)
	// Set stores value for ttl; ttl <= 0 means the driver's default expiration.
	Set(ctx context.Context, key string, value []byte, ttl time.Duration) error
	// Delete removes the key; deleting a missing key is not an error.
	Delete(ctx context.Context, key string) error
	// Close releases driver resources.
	Close() error
}

// Config selects and configures a driver.
type Config struct {
	Type     string // "inmemory" or "redis"
	Redis    RedisConfig
	InMemory InMemoryConfig
}

// RedisConfig configures the Redis driver.
type RedisConfig struct {
	Addr     string
	Password string
	DB       int
}

// InMemoryConfig configures the in-memory driver.
type InMemoryConfig struct {
	DefaultExpiration time.Duration // TTL used when Set gets ttl <= 0
	CleanupInterval   time.Duration // how often expired entries are purged
}

// ErrUnknownDriver is returned by New for an unsupported Config.Type.
var ErrUnknownDriver = errors.New("cache: unknown driver")

// New builds a Cache for cfg.Type and verifies connectivity for remote drivers.
func New(ctx context.Context, cfg Config) (Cache, error) {
	switch cfg.Type {
	case "", "inmemory":
		return NewInMemory(cfg.InMemory), nil
	case "redis":
		return NewRedis(ctx, cfg.Redis)
	default:
		return nil, fmt.Errorf("%w: %q", ErrUnknownDriver, cfg.Type)
	}
}
