// Package httpserver wraps net/http with the pieces every service needs: timeouts,
// graceful shutdown, request logging, liveness/readiness probes and Prometheus metrics.
// Any router that implements http.Handler can be mounted (the standard ServeMux by
// default; gin, chi or echo work the same way).
package httpserver

import (
	"context"
	"errors"
	"fmt"
	"net"
	"net/http"
	"sync/atomic"
	"time"

	"github.com/prometheus/client_golang/prometheus/promhttp"
	"github.com/sirupsen/logrus"
)

// Config holds listener settings.
type Config struct {
	Addr            string
	ReadTimeout     time.Duration
	WriteTimeout    time.Duration
	ShutdownTimeout time.Duration
}

// ReadyFunc reports whether the service can take traffic (dependencies reachable).
type ReadyFunc func(ctx context.Context) error

// Server is an http.Server with probes and metrics mounted next to the application handler.
type Server struct {
	cfg   Config
	srv   *http.Server
	ready atomic.Pointer[ReadyFunc]
}

// New builds a Server. app receives every request that is not a probe or /metrics.
func New(cfg Config, app http.Handler) *Server {
	if cfg.ShutdownTimeout <= 0 {
		cfg.ShutdownTimeout = 10 * time.Second
	}
	s := &Server{cfg: cfg}

	root := http.NewServeMux()
	root.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write([]byte("ok"))
	})
	root.HandleFunc("GET /readyz", s.handleReady)
	root.Handle("GET /metrics", promhttp.Handler())
	root.Handle("/", app)

	s.srv = &http.Server{
		Addr:              cfg.Addr,
		Handler:           logging(root),
		ReadTimeout:       cfg.ReadTimeout,
		ReadHeaderTimeout: cfg.ReadTimeout,
		WriteTimeout:      cfg.WriteTimeout,
	}
	return s
}

// SetReady installs the readiness check; without one /readyz always returns 200.
func (s *Server) SetReady(fn ReadyFunc) {
	s.ready.Store(&fn)
}

// Run serves until ctx is cancelled, then shuts down gracefully within ShutdownTimeout.
func (s *Server) Run(ctx context.Context) error {
	ln, err := net.Listen("tcp", s.cfg.Addr)
	if err != nil {
		return fmt.Errorf("http: listen %s: %w", s.cfg.Addr, err)
	}
	logrus.WithField("addr", ln.Addr().String()).Info("http: listening")

	errCh := make(chan error, 1)
	go func() { errCh <- s.srv.Serve(ln) }()

	select {
	case err := <-errCh:
		if errors.Is(err, http.ErrServerClosed) {
			return nil
		}
		return fmt.Errorf("http: serve: %w", err)
	case <-ctx.Done():
	}

	shutdownCtx, cancel := context.WithTimeout(context.Background(), s.cfg.ShutdownTimeout)
	defer cancel()
	if err := s.srv.Shutdown(shutdownCtx); err != nil {
		return fmt.Errorf("http: shutdown: %w", err)
	}
	logrus.Info("http: stopped")
	return nil
}

// Handler exposes the full handler (probes, metrics, app) for tests.
func (s *Server) Handler() http.Handler { return s.srv.Handler }

func (s *Server) handleReady(w http.ResponseWriter, r *http.Request) {
	if fn := s.ready.Load(); fn != nil {
		if err := (*fn)(r.Context()); err != nil {
			http.Error(w, "not ready: "+err.Error(), http.StatusServiceUnavailable)
			return
		}
	}
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write([]byte("ready"))
}

// statusWriter records the response status for the access log.
type statusWriter struct {
	http.ResponseWriter
	status int
}

func (w *statusWriter) WriteHeader(code int) {
	w.status = code
	w.ResponseWriter.WriteHeader(code)
}

// logging writes one structured access-log line per request, skipping probes and metrics.
func logging(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		sw := &statusWriter{ResponseWriter: w, status: http.StatusOK}
		start := time.Now()
		next.ServeHTTP(sw, r)
		switch r.URL.Path {
		case "/healthz", "/readyz", "/metrics":
			return
		}
		logrus.WithFields(logrus.Fields{
			"method":   r.Method,
			"path":     r.URL.Path,
			"status":   sw.status,
			"duration": time.Since(start).String(),
		}).Debug("http: request")
	})
}
