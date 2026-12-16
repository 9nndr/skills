import pytest
from unittest.mock import MagicMock
from popperian_sre.query_executor import QueryExecutor

def test_endpoint_allowlist():
    # Ensure QueryExecutor only hits /_plugins/_ppl and nothing else
    client_mock = MagicMock()
    client_mock.transport.perform_request.return_value = {"hits": []}
    
    executor = QueryExecutor(client_mock)
    executor.execute_ppl("search source=logs-*")
    
    # Verify the exact endpoint called
    client_mock.transport.perform_request.assert_called_once()
    args, kwargs = client_mock.transport.perform_request.call_args
    assert args[0] == "POST"
    assert args[1] == "/_plugins/_ppl"

def test_banned_token_never_reaches_the_client():
    # An invalid query must short-circuit before any request is made.
    client_mock = MagicMock()
    executor = QueryExecutor(client_mock)

    result = executor.execute_ppl("search source=logs-* | delete")

    assert result["status"] == "QUERY_FAILED"
    client_mock.transport.perform_request.assert_not_called()

def test_transport_exception_is_caught_and_reported_as_query_failed():
    client_mock = MagicMock()
    client_mock.transport.perform_request.side_effect = ConnectionError("cluster unreachable")
    executor = QueryExecutor(client_mock)

    result = executor.execute_ppl("search source=logs-*")

    assert result["status"] == "QUERY_FAILED"
    assert "cluster unreachable" in result["error"]
