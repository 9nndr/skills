package consumer

import (
	"context"
	"testing"

	"github.com/segmentio/kafka-go"
	"github.com/stretchr/testify/require"
)

// TestRun_ValidatesConfig checks that an incomplete config fails fast, before dialing.
func TestRun_ValidatesConfig(t *testing.T) {
	noop := func(context.Context, kafka.Message) error { return nil }
	require.Error(t, Run(context.Background(), Config{}, noop))
	require.Error(t, Run(context.Background(), Config{Brokers: []string{"b:9092"}, GroupID: "g"}, noop))
}
