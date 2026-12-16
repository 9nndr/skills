# syntax=docker/dockerfile:1.7
# Multi-stage build of {{BINARY}}:
#   builder → downloads modules, runs vet + unit tests, builds a static binary
#   gosec   → static security analysis on the same sources (fails the build on findings)
#   final   → scratch image with the binary, config, CA certificates and nothing else
# One image, many roles: `docker run image serve|worker|migrate|version`.
ARG GO_VERSION={{GO_VERSION}}

# ---------- builder ----------
FROM golang:${GO_VERSION} AS builder
ARG VERSION=dev
ARG COMMIT=none
WORKDIR /src
{{#if private}}

# Private Go modules: credentials are mounted as a BuildKit secret and never stored in a layer.
# Build with: docker build --secret id=netrc,src=$HOME/.netrc ...
ENV GOPRIVATE='{{PRIVATE_MODULES}}'
COPY go.mod go.sum ./
RUN --mount=type=secret,id=netrc,target=/root/.netrc go mod download
{{else}}

# If the service ever needs private Go modules, mount credentials as a BuildKit secret
# (never COPY them): uncomment the two lines below and build with
#   docker build --secret id=netrc,src=$HOME/.netrc ...
# ENV GOPRIVATE='git.example.com/org/*'
COPY go.mod go.sum ./
RUN go mod download
# RUN --mount=type=secret,id=netrc,target=/root/.netrc go mod download
{{/if}}

COPY . .
# Unit tests only: integration tests carry the `integration` build tag and need real services.
RUN go vet ./... && go test -short ./...
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -tags timetzdata \
      -ldflags="-s -w -X {{MODULE}}/cmd.version=${VERSION} -X {{MODULE}}/cmd.commit=${COMMIT}" \
      -o /out/app . \
    && mkdir -p /out/tmp

# ---------- gosec ----------
# Reuses the builder's module cache, so no network and no credentials are needed here.
FROM builder AS gosec
{{#if grpc}}
# Generated protobuf code (api/gen) uses unsafe by design and is excluded; hand-written code is scanned.
RUN go run github.com/securego/gosec/v2/cmd/gosec@v{{V_GOSEC}} -exclude-dir=api/gen ./...
{{else}}
RUN go run github.com/securego/gosec/v2/cmd/gosec@v{{V_GOSEC}} ./...
{{/if}}

# ---------- final ----------
FROM scratch
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder --chown=65534:65534 /out/tmp /tmp
# Taking the binary from the gosec stage makes the scan a hard dependency of the image.
COPY --from=gosec /out/app /app
COPY config.yaml /config.yaml
{{#if db}}
COPY migrations /migrations
{{/if}}

USER 65534:65534
ENV TZ=UTC
ENTRYPOINT ["/app"]
{{#if profile_service}}
CMD ["serve"]
{{/if}}
{{#if profile_worker}}
CMD ["worker"]
{{/if}}
