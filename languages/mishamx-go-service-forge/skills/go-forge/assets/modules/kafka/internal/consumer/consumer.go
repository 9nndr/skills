// Package consumer reads Kafka topics with segmentio/kafka-go and hands every message
// to a Handler. Offsets are committed only after the handler returns nil, so a crash
// or a handler error re-delivers the message (at-least-once). Make handlers idempotent.
package consumer

import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/segmentio/kafka-go"
	"github.com/sirupsen/logrus"
	"golang.org/x/sync/errgroup"
)

// Config describes the consumer group.
type Config struct {
	Brokers []string
	GroupID string
	Topics  []string
}

// Handler processes one message. Returning an error leaves the offset uncommitted;
// the consumer logs the error, waits RetryDelay and reads the message again.
type Handler func(ctx context.Context, msg kafka.Message) error

// Options tunes the consumer loop.
type Options struct {
	RetryDelay time.Duration // pause after a handler error (default 1s)
}

// Run consumes every topic in cfg.Topics (one reader per topic) until ctx is cancelled.
func Run(ctx context.Context, cfg Config, handler Handler, opts ...Options) error {
	if len(cfg.Brokers) == 0 || cfg.GroupID == "" || len(cfg.Topics) == 0 {
		return errors.New("consumer: brokers, group_id and topics are required")
	}
	var o Options
	if len(opts) > 0 {
		o = opts[0]
	}
	if o.RetryDelay <= 0 {
		o.RetryDelay = time.Second
	}

	g, ctx := errgroup.WithContext(ctx)
	for _, topic := range cfg.Topics {
		g.Go(func() error { return consumeTopic(ctx, cfg, topic, handler, o) })
	}
	return g.Wait()
}

// consumeTopic runs the fetch → handle → commit loop for one topic.
func consumeTopic(ctx context.Context, cfg Config, topic string, handler Handler, o Options) error {
	r := kafka.NewReader(kafka.ReaderConfig{
		Brokers:  cfg.Brokers,
		GroupID:  cfg.GroupID,
		Topic:    topic,
		MinBytes: 1,
		MaxBytes: 10 << 20,
	})
	defer func() {
		if err := r.Close(); err != nil {
			logrus.WithError(err).WithField("topic", topic).Warn("consumer: close reader")
		}
	}()
	log := logrus.WithFields(logrus.Fields{"topic": topic, "group": cfg.GroupID})
	log.Info("consumer: started")

	for {
		msg, err := r.FetchMessage(ctx)
		if err != nil {
			if errors.Is(err, context.Canceled) || errors.Is(err, context.DeadlineExceeded) {
				log.Info("consumer: stopped")
				return nil
			}
			return fmt.Errorf("consumer: fetch %s: %w", topic, err)
		}

		for {
			if err = handler(ctx, msg); err == nil {
				break
			}
			log.WithError(err).WithFields(logrus.Fields{"partition": msg.Partition, "offset": msg.Offset}).
				Error("consumer: handler failed, retrying")
			select {
			case <-ctx.Done():
				return nil
			case <-time.After(o.RetryDelay):
			}
		}

		if err := r.CommitMessages(ctx, msg); err != nil {
			if ctx.Err() != nil {
				return nil
			}
			return fmt.Errorf("consumer: commit %s: %w", topic, err)
		}
	}
}
