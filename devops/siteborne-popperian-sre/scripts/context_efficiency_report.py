#!/usr/bin/env python3
"""
Measures, rather than claims, this skill's agent-context footprint:

1. SKILL.md's actual token cost (the always-loaded frontmatter vs. the
   on-activation body), checked against the Agent Skills spec's progressive
   disclosure budget.
2. The token cost of the PPL "schema + datarows" response shape this skill
   uses vs. a verbose per-document JSON shape (what a raw _search call would
   look like), on real fixture data from this repo.
3. The worst-case token cost of a query result before and after
   QueryExecutor's max_rows_in_context bound (src/popperian_sre/query_executor.py).

Requires `tiktoken` (dev-only; not a runtime dependency of the skill itself).
Usage: python3 scripts/context_efficiency_report.py
"""
import json
import os
import sys

try:
    import tiktoken
except ImportError:
    print("This report needs tiktoken: pip install tiktoken", file=sys.stderr)
    sys.exit(1)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from popperian_sre.query_executor import QueryExecutor  # noqa: E402

ENC = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(ENC.encode(text))


def measure_skill_md():
    path = os.path.join(BASE_DIR, "skills", "popperian-sre", "SKILL.md")
    content = open(path).read()
    _, frontmatter, body = content.split("---", 2)
    return {
        "frontmatter_tokens": count_tokens(frontmatter),
        "body_tokens": count_tokens(body),
        "total_tokens": count_tokens(content),
        # Budgets from opensearch-project/opensearch-agent-skills' own
        # DEVELOPER_GUIDE.md: "Metadata (~100 tokens) -- always loaded" and
        # "SKILL.md body (< 5000 tokens) -- loaded when skill activates".
        "frontmatter_budget": 100,
        "body_budget": 5000,
    }


def measure_response_shapes():
    fixture_path = os.path.join(BASE_DIR, "scenarios", "db_lock", "db_lock_fixture.ndjson")
    lines = open(fixture_path).readlines()
    docs = [json.loads(lines[i + 1]) for i in range(0, len(lines), 2) if "traceId" in json.loads(lines[i + 1])][:20]

    verbose = json.dumps([{"_index": "traces-2026.08", "_id": str(i), "_score": 1.0, "_source": d} for i, d in enumerate(docs)])
    schema = [{"name": k, "type": "auto"} for k in docs[0].keys()]
    datarows = [list(d.values()) for d in docs]
    compact = json.dumps({"schema": schema, "datarows": datarows})

    verbose_tokens = count_tokens(verbose)
    compact_tokens = count_tokens(compact)

    return {
        "sample_size": len(docs),
        "fields_per_doc": len(docs[0]),
        "verbose_search_style_tokens": verbose_tokens,
        "ppl_datarows_style_tokens": compact_tokens,
        "reduction_pct": round((1 - compact_tokens / verbose_tokens) * 100, 1),
    }


def measure_context_bound(shape):
    marginal_tokens_per_row = (shape["ppl_datarows_style_tokens"] - shape["sample_size"]) / shape["sample_size"]
    unbounded_worst_case = 20 + 500 * marginal_tokens_per_row  # max_rows default = 500
    bounded_worst_case = 20 + QueryExecutor.DEFAULT_MAX_ROWS_IN_CONTEXT * marginal_tokens_per_row
    workflow_queries = 6  # this skill's own benchmark: ~5.8 queries per full_popperian investigation

    return {
        "marginal_tokens_per_row": round(marginal_tokens_per_row, 1),
        "max_rows_safety_cap": 500,
        "max_rows_in_context_default": QueryExecutor.DEFAULT_MAX_ROWS_IN_CONTEXT,
        "single_query_worst_case_unbounded_tokens": round(unbounded_worst_case),
        "single_query_worst_case_bounded_tokens": round(bounded_worst_case),
        "six_query_investigation_worst_case_unbounded_tokens": round(workflow_queries * unbounded_worst_case),
        "six_query_investigation_worst_case_bounded_tokens": round(workflow_queries * bounded_worst_case),
    }


def main():
    skill_md = measure_skill_md()
    shapes = measure_response_shapes()
    bound = measure_context_bound(shapes)

    report = {
        "skill_md": skill_md,
        "response_shape_comparison": shapes,
        "query_result_context_bound": bound,
    }

    out_dir = os.path.join(BASE_DIR, "artifacts", "context-efficiency")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))

    ok = (
        skill_md["frontmatter_tokens"] <= skill_md["frontmatter_budget"]
        and skill_md["body_tokens"] <= skill_md["body_budget"]
    )
    if not ok:
        print("\nSKILL.md exceeds its progressive-disclosure token budget.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
