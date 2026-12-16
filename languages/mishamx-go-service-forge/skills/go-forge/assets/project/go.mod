module {{MODULE}}

go {{GO_VERSION}}

require (
	github.com/sirupsen/logrus {{V_LOGRUS}}
	github.com/spf13/cobra {{V_COBRA}}
	github.com/spf13/viper {{V_VIPER}}
	github.com/stretchr/testify {{V_TESTIFY}}
{{#if serve workercmd}}
	golang.org/x/sync {{V_XSYNC}}
{{/if}}
{{#if db}}
	github.com/jackc/pgx/v5 {{V_PGX}}
	github.com/rubenv/sql-migrate {{V_SQLMIGRATE}}
{{/if}}
{{#if cache}}
	github.com/patrickmn/go-cache {{V_GOCACHE}}
	github.com/redis/go-redis/v9 {{V_GOREDIS}}
{{/if}}
{{#if http}}
	github.com/prometheus/client_golang {{V_PROMETHEUS}}
{{/if}}
{{#if grpc}}
	google.golang.org/grpc {{V_GRPC}}
	google.golang.org/protobuf {{V_PROTOBUF}}
{{/if}}
{{#if kafka}}
	github.com/segmentio/kafka-go {{V_KAFKAGO}}
{{/if}}
)
