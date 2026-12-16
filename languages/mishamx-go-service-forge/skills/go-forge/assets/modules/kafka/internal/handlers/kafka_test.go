package handlers

import (
	"context"
	"testing"

	"github.com/segmentio/kafka-go"
	"github.com/stretchr/testify/require"
)

// TestKafka_Handle checks that the default handler accepts a message.
func TestKafka_Handle(t *testing.T) {
	h := NewKafka()
	require.NoError(t, h.Handle(context.Background(), kafka.Message{Topic: "t", Key: []byte("k"), Value: []byte("{}")}))
}
