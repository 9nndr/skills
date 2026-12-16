package httpserver

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/stretchr/testify/require"
)

// TestProbesAndApp checks /healthz, /readyz, /metrics and routing to the app handler.
func TestProbesAndApp(t *testing.T) {
	app := http.NewServeMux()
	app.HandleFunc("GET /hello", func(w http.ResponseWriter, _ *http.Request) { _, _ = w.Write([]byte("hi")) })
	s := New(Config{Addr: ":0"}, app)

	get := func(path string) *httptest.ResponseRecorder {
		rec := httptest.NewRecorder()
		s.Handler().ServeHTTP(rec, httptest.NewRequest(http.MethodGet, path, nil))
		return rec
	}

	require.Equal(t, http.StatusOK, get("/healthz").Code)
	require.Equal(t, http.StatusOK, get("/readyz").Code)
	require.Equal(t, http.StatusOK, get("/metrics").Code)
	require.Equal(t, "hi", get("/hello").Body.String())
	require.Equal(t, http.StatusNotFound, get("/nope").Code)

	s.SetReady(func(context.Context) error { return errors.New("db down") })
	require.Equal(t, http.StatusServiceUnavailable, get("/readyz").Code)
}

// TestRun_StopsOnContext checks graceful shutdown on context cancellation.
func TestRun_StopsOnContext(t *testing.T) {
	s := New(Config{Addr: "127.0.0.1:0"}, http.NotFoundHandler())
	ctx, cancel := context.WithCancel(context.Background())
	done := make(chan error, 1)
	go func() { done <- s.Run(ctx) }()
	cancel()
	require.NoError(t, <-done)
}
