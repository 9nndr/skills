import pytest
from unittest.mock import MagicMock
from popperian_sre.query_executor import QueryExecutor


def _response_with_rows(n):
    return {
        "schema": [{"name": "duration_ms", "type": "double"}],
        "datarows": [[100 + i] for i in range(n)],
        "total": n,
        "size": n,
    }


def test_result_within_the_default_bound_is_returned_untouched():
    client = MagicMock()
    client.transport.perform_request.return_value = _response_with_rows(5)
    executor = QueryExecutor(client)

    result = executor.execute_ppl("source=traces-*")

    assert len(result["data"]["datarows"]) == 5
    assert "rows_shown" not in result["data"]
    assert "rows_truncated_for_context" not in result["data"]


def test_result_beyond_the_default_bound_is_truncated_for_context():
    client = MagicMock()
    client.transport.perform_request.return_value = _response_with_rows(500)
    executor = QueryExecutor(client)

    result = executor.execute_ppl("source=traces-*")

    assert len(result["data"]["datarows"]) == QueryExecutor.DEFAULT_MAX_ROWS_IN_CONTEXT == 20
    assert result["data"]["rows_shown"] == 20
    assert result["data"]["rows_truncated_for_context"] == 480
    # The true count from OpenSearch's own response is preserved, not overwritten.
    assert result["data"]["total"] == 500


def test_max_rows_in_context_is_configurable():
    client = MagicMock()
    client.transport.perform_request.return_value = _response_with_rows(500)
    executor = QueryExecutor(client)

    result = executor.execute_ppl("source=traces-*", max_rows_in_context=3)

    assert len(result["data"]["datarows"]) == 3
    assert result["data"]["rows_truncated_for_context"] == 497


def test_max_rows_in_context_none_disables_truncation():
    client = MagicMock()
    client.transport.perform_request.return_value = _response_with_rows(500)
    executor = QueryExecutor(client)

    result = executor.execute_ppl("source=traces-*", max_rows_in_context=None)

    assert len(result["data"]["datarows"]) == 500
    assert "rows_shown" not in result["data"]


def test_result_hash_covers_the_full_untruncated_response_not_just_the_sample():
    # Auditability shouldn't degrade because the agent only saw a sample --
    # the hash must be a fingerprint of everything OpenSearch actually
    # returned, so it stays independently reproducible/verifiable.
    client = MagicMock()
    client.transport.perform_request.return_value = _response_with_rows(500)
    executor = QueryExecutor(client)

    truncated = executor.execute_ppl("source=traces-*", max_rows_in_context=5)
    full = executor.execute_ppl("source=traces-*", max_rows_in_context=None)

    assert truncated["result_hash"] == full["result_hash"]
    assert len(truncated["data"]["datarows"]) == 5
    assert len(full["data"]["datarows"]) == 500


def test_response_with_no_datarows_is_unaffected():
    client = MagicMock()
    client.transport.perform_request.return_value = {"acknowledged": True}
    executor = QueryExecutor(client)

    result = executor.execute_ppl("source=traces-*")

    assert result["data"] == {"acknowledged": True}
