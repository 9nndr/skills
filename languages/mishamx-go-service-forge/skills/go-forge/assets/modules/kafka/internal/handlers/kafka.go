// Package handlers is the transport layer: it decodes incoming HTTP requests or Kafka
// messages and calls the service layer. No business logic lives here.
package handlers

import (
	"context"

	"github.com/segmentio/kafka-go"
	"github.com/sirupsen/logrus"
)

// Kafka handles messages delivered by internal/consumer.
type Kafka struct {
	// Add service dependencies here, e.g. orders *service.Orders.
}

// NewKafka builds the handler with its dependencies.
func NewKafka() *Kafka {
	return &Kafka{}
}

// Handle processes one message. It must be idempotent: the offset is committed only
// after it returns nil, so the same message can be delivered more than once.
// Return an error only for transient failures (the message is retried); log and
// return nil for malformed messages, otherwise one bad record blocks the partition.
func (h *Kafka) Handle(_ context.Context, msg kafka.Message) error {
	logrus.WithFields(logrus.Fields{
		"topic":     msg.Topic,
		"partition": msg.Partition,
		"offset":    msg.Offset,
		"key":       string(msg.Key),
	}).Debug("kafka: message received")
	// Decode msg.Value and call the service layer here.
	return nil
}
