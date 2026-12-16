#!/usr/bin/env python3
"""Discover OpenSearch indexes and telemetry signals.

Credentials are read only from OPENSEARCH_USER / OPENSEARCH_PASSWORD -- not
accepted as CLI arguments, since a --password flag would put the credential
in process listings (ps, /proc) visible to other users on the host.
"""
import os
import json
import argparse
from opensearchpy import OpenSearch
from popperian_sre.schema_discovery import SchemaDiscovery

def main():
    parser = argparse.ArgumentParser(description="Discover OpenSearch indexes and signals")
    parser.add_argument("--host", default="localhost", help="OpenSearch host")
    parser.add_argument("--port", type=int, default=9200, help="OpenSearch port")
    parser.add_argument("--no-ssl", action="store_true", help="Disable TLS (default: on, matching the docker-compose demo cluster's security plugin)")
    parser.add_argument(
        "--insecure", action="store_true",
        help=(
            "Skip TLS certificate verification (e.g. for the docker-compose demo cluster's "
            "self-signed cert). Off by default -- credentials otherwise traverse an unverified "
            "connection, a MITM exposure against a real cluster."
        )
    )

    args = parser.parse_args()

    client = OpenSearch(
        hosts=[{'host': args.host, 'port': args.port}],
        http_auth=(
            os.environ.get("OPENSEARCH_USER", "admin"),
            os.environ.get("OPENSEARCH_PASSWORD", "S3cur3!P@ssw0rd99"),
        ),
        use_ssl=not args.no_ssl,
        verify_certs=not args.insecure
    )
    
    discovery = SchemaDiscovery(client)
    
    print(json.dumps({
        "signals": discovery.get_available_signals(),
        "indexes": discovery.discover_indexes()
    }, indent=2))

if __name__ == "__main__":
    main()
