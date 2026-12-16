BINARY  := {{BINARY}}
MODULE  := {{MODULE}}
IMAGE   ?= $(BINARY):local
VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo dev)
COMMIT  ?= $(shell git rev-parse --short HEAD 2>/dev/null || echo none)
LDFLAGS := -s -w -X $(MODULE)/cmd.version=$(VERSION) -X $(MODULE)/cmd.commit=$(COMMIT)
{{#if private}}
GOPRIVATE     := {{PRIVATE_MODULES}}
DOCKER_SECRET := --secret id=netrc,src=$(HOME)/.netrc
export GOPRIVATE
{{/if}}

{{#if grpc}}
# Generated protobuf code is excluded from gosec (it uses unsafe by design); hand-written code is always scanned.
GOSEC_FLAGS := -exclude-dir=api/gen
{{/if}}

.PHONY: build run test test-integration lint secure fmt tidy docker-build all-tests migrate proto help

## build: compile a static binary into bin/
build:
	CGO_ENABLED=0 go build -trimpath -tags timetzdata -ldflags "$(LDFLAGS)" -o bin/$(BINARY) .

## run: run the default command with local config (.env is loaded if present)
run:
	@set -a; [ -f .env ] && . ./.env; set +a; go run . {{DEFAULT_CMD}}

## test: unit tests (what the Docker build runs)
test:
	go test -short -race -cover ./...

## test-integration: tests tagged `integration`; need TEST_DB_DSN / TEST_REDIS_ADDR (see README)
test-integration:
	go test -race -tags integration ./...

## lint: static analysis with golangci-lint
lint:
	golangci-lint run ./...

## secure: security scan with the same pinned gosec the Docker build runs
secure:
	go run github.com/securego/gosec/v2/cmd/gosec@v{{V_GOSEC}} -quiet $(GOSEC_FLAGS) ./...

## fmt: gofmt all packages
fmt:
	gofmt -w -l .

## tidy: go mod tidy
tidy:
	go mod tidy

## docker-build: multi-stage image (vet, unit tests, gosec, scratch)
docker-build:
	DOCKER_BUILDKIT=1 docker build $(DOCKER_SECRET) --build-arg VERSION=$(VERSION) --build-arg COMMIT=$(COMMIT) -t $(IMAGE) .

## all-tests: everything CI runs: vet, unit tests, gosec, lint
all-tests:
	go vet ./... && go test -short -race ./... && $(MAKE) secure && golangci-lint run ./... && echo "OK"
{{#if grpc}}

## proto: regenerate api/gen from api/proto (needs protoc; plugins are installed at pinned versions)
proto:
	@test -n "$$(find api/proto -name '*.proto' 2>/dev/null)" || { echo "no .proto files under api/proto"; exit 1; }
	GOBIN=$(CURDIR)/bin go install google.golang.org/protobuf/cmd/protoc-gen-go@{{V_PROTOBUF}}
	GOBIN=$(CURDIR)/bin go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@{{V_PROTOC_GEN_GO_GRPC}}
	mkdir -p api/gen && PATH="$(CURDIR)/bin:$$PATH" protoc -I api/proto \
	  --go_out=api/gen --go_opt=paths=source_relative \
	  --go-grpc_out=api/gen --go-grpc_opt=paths=source_relative \
	  $$(find api/proto -name '*.proto')
{{/if}}
{{#if db}}

## migrate: apply pending migrations (uses {{PREFIX}}_DB_* variables; `make migrate ARGS="down 1"` rolls back)
migrate:
	@set -a; [ -f .env ] && . ./.env; set +a; go run . migrate $(ARGS)
{{/if}}

## help: list targets
help:
	@grep -E '^## ' $(MAKEFILE_LIST) | sed 's/^## //' | awk -F: '{printf "  %-18s%s\n", $$1, $$2}'
