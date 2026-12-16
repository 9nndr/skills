// Package grpcserver wraps google.golang.org/grpc with graceful shutdown, the standard
// health service (used by Kubernetes probes and load balancers) and reflection (used by
// grpcurl and similar tools). Register application services on Server() before Run.
package grpcserver

import (
	"context"
	"fmt"
	"net"

	"github.com/sirupsen/logrus"
	"google.golang.org/grpc"
	"google.golang.org/grpc/health"
	healthpb "google.golang.org/grpc/health/grpc_health_v1"
	"google.golang.org/grpc/reflection"
)

// Config holds listener settings.
type Config struct {
	Addr string
}

// Server owns a grpc.Server and its health service.
type Server struct {
	cfg    Config
	srv    *grpc.Server
	health *health.Server
}

// New builds a Server with health and reflection registered. Interceptors (logging,
// metrics, auth) are passed as grpc.ServerOption values.
func New(cfg Config, opts ...grpc.ServerOption) *Server {
	s := &Server{cfg: cfg, srv: grpc.NewServer(opts...), health: health.NewServer()}
	healthpb.RegisterHealthServer(s.srv, s.health)
	reflection.Register(s.srv)
	return s
}

// Server returns the underlying grpc.Server for service registration:
//
//	pb.RegisterOrdersServer(s.Server(), ordersHandler)
func (s *Server) Server() *grpc.Server { return s.srv }

// SetServing flips the overall health status reported to probes.
func (s *Server) SetServing(serving bool) {
	status := healthpb.HealthCheckResponse_NOT_SERVING
	if serving {
		status = healthpb.HealthCheckResponse_SERVING
	}
	s.health.SetServingStatus("", status)
}

// Run serves until ctx is cancelled, then stops gracefully.
func (s *Server) Run(ctx context.Context) error {
	ln, err := net.Listen("tcp", s.cfg.Addr)
	if err != nil {
		return fmt.Errorf("grpc: listen %s: %w", s.cfg.Addr, err)
	}
	logrus.WithField("addr", ln.Addr().String()).Info("grpc: listening")
	s.SetServing(true)

	errCh := make(chan error, 1)
	go func() { errCh <- s.srv.Serve(ln) }()

	select {
	case err := <-errCh:
		if err != nil {
			return fmt.Errorf("grpc: serve: %w", err)
		}
		return nil
	case <-ctx.Done():
	}

	s.SetServing(false)
	s.srv.GracefulStop()
	logrus.Info("grpc: stopped")
	return nil
}
