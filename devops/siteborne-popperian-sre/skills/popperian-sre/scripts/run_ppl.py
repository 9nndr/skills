#!/usr/bin/env python3
"""Run a validated, read-only PPL query.

Credentials are read only from OPENSEARCH_USER / OPENSEARCH_PASSWORD -- not
accepted as CLI arguments, since a --password flag would put the credential
in process listings (ps, /proc) visible to other users on the host.
"""
import sys
import json
import argparse
from opensearchpy import OpenSearch

# Add src to path so we can import popperian_sre
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../src')))

from popperian_sre.query_executor import QueryExecutor

def main():
    parser = argparse.ArgumentParser(description="Run PPL query securely")
    parser.add_argument("query", help="PPL Query to execute")
    parser.add_argument("--host", default="localhost", help="OpenSearch host")
    parser.add_argument("--port", type=int, default=9200, help="OpenSearch port")
    parser.add_argument("--no-ssl", action="store_true", help="Disable TLS (default: on, matching the docker-compose demo cluster's security plugin)")
    parser.add_argument(
        "--insecure", action="store_true",
        help=(
            "Skip TLS certificate verification (e.g. for the docker-compose demo cluster's "
            "self-signed cert). Off by default -- credentials and query results otherwise "
            "traverse an unverified connection, a MITM exposure against a real cluster."
        )
    )
    parser.add_argument(
        "--max-rows-in-context", type=int, default=QueryExecutor.DEFAULT_MAX_ROWS_IN_CONTEXT,
        help=(
            "Cap on datarows printed to stdout (which the agent reads into its context), "
            f"independent of the query's own row cap. Default {QueryExecutor.DEFAULT_MAX_ROWS_IN_CONTEXT}. "
            "Pass 0 to disable and print every row."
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

    executor = QueryExecutor(client)
    max_rows_in_context = None if args.max_rows_in_context == 0 else args.max_rows_in_context
    result = executor.execute_ppl(args.query, max_rows_in_context=max_rows_in_context)

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
