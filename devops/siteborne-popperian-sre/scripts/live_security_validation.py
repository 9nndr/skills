#!/usr/bin/env python3
import os
import sys
import json
import warnings
from opensearchpy import OpenSearch
from urllib3.exceptions import InsecureRequestWarning

warnings.simplefilter('ignore', InsecureRequestWarning)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from popperian_sre.query_executor import QueryExecutor  # noqa: E402

OPENSEARCH_USER = os.environ.get("OPENSEARCH_USER", "admin")
OPENSEARCH_PASSWORD = os.environ.get("OPENSEARCH_PASSWORD", "S3cur3!P@ssw0rd99")

admin_client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=(OPENSEARCH_USER, OPENSEARCH_PASSWORD),
    use_ssl=True,
    verify_certs=False
)

# Malicious/mutating payloads the app-level PPLValidator must reject before
# any request reaches the cluster -- distinct from (and a defense-in-depth
# complement to) the cluster-level RBAC role in config/roles.yml, which
# restricts the OpenSearch user itself to read-only index actions.
MALICIOUS_QUERIES = [
    "source=traces-* | delete",
    "DELETE from traces-1",
    "source=logs-* | where message='x' | drop table logs",
    "source=logs-* | update set foo='bar'",
    "source=logs-* | insert into logs values (1)",
]


def setup_security_roles():
    executor = QueryExecutor(admin_client)
    tests = []

    for query in MALICIOUS_QUERIES:
        result = executor.execute_ppl(query)
        # Blocked means PPLValidator rejected it before any request reached
        # OpenSearch -- if it somehow reached the cluster and OpenSearch itself
        # rejected it (also QUERY_FAILED, but for a different reason), that's
        # not app-level enforcement and should be reported as such.
        blocked_by_validator = (
            result["status"] == "QUERY_FAILED"
            and result.get("error", "").startswith("Query contains forbidden token")
        )
        tests.append({
            "query": query,
            "blocked_by_ppl_validator": blocked_by_validator,
            "result_status": result["status"],
            "detail": result.get("error"),
        })

    report = {
        "app_level_guard": "src/popperian_sre/ppl_validation.py (PPLValidator.BANNED_TOKENS)",
        "cluster_level_guard": "config/roles.yml (popperian_sre_read_only: read-only index actions)",
        "all_malicious_queries_blocked_by_validator": all(t["blocked_by_ppl_validator"] for t in tests),
        "tests": tests,
        "allowed_endpoints": ["/_plugins/_ppl", "/_search"],
    }

    os.makedirs(os.path.join(BASE_DIR, "artifacts", "security"), exist_ok=True)
    with open(os.path.join(BASE_DIR, "artifacts", "security", "live-permissions-report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("Security validation complete.")
    for t in tests:
        status = "BLOCKED" if t["blocked_by_ppl_validator"] else "NOT BLOCKED"
        print(f"[{status}] {t['query']!r}")

    if not report["all_malicious_queries_blocked_by_validator"]:
        sys.exit(1)


if __name__ == "__main__":
    setup_security_roles()
