import pytest
from unittest.mock import MagicMock
from popperian_sre.incident_retrieval import IncidentRetrieval


def test_returns_empty_list_when_index_does_not_exist():
    client = MagicMock()
    client.indices.exists.return_value = False

    retrieval = IncidentRetrieval(client)
    result = retrieval.retrieve_analogues(query_vector=[0.1, 0.2, 0.3])

    assert result == []
    client.search.assert_not_called()


def test_returns_source_documents_from_knn_hits():
    client = MagicMock()
    client.indices.exists.return_value = True
    client.search.return_value = {
        "hits": {
            "hits": [
                {"_id": "1", "_score": 0.98, "_source": {"service": "checkout-service", "cause": "db_lock"}},
                {"_id": "2", "_score": 0.91, "_source": {"service": "checkout-service", "cause": "cpu_saturation"}},
            ]
        }
    }

    retrieval = IncidentRetrieval(client)
    result = retrieval.retrieve_analogues(query_vector=[0.1, 0.2, 0.3], k=2)

    assert result == [
        {"service": "checkout-service", "cause": "db_lock"},
        {"service": "checkout-service", "cause": "cpu_saturation"},
    ]


def test_knn_query_uses_the_requested_vector_and_k():
    client = MagicMock()
    client.indices.exists.return_value = True
    client.search.return_value = {"hits": {"hits": []}}

    retrieval = IncidentRetrieval(client, index_name="historical-incidents")
    retrieval.retrieve_analogues(query_vector=[1.0, 2.0, 3.0], k=5)

    _, kwargs = client.search.call_args
    assert kwargs["index"] == "historical-incidents"
    knn = kwargs["body"]["query"]["knn"]["incident_vector"]
    assert knn["vector"] == [1.0, 2.0, 3.0]
    assert knn["k"] == 5
    assert "filter" not in knn


def test_service_filter_is_applied_when_provided():
    client = MagicMock()
    client.indices.exists.return_value = True
    client.search.return_value = {"hits": {"hits": []}}

    retrieval = IncidentRetrieval(client)
    retrieval.retrieve_analogues(query_vector=[0.1, 0.2, 0.3], service="payment-service")

    _, kwargs = client.search.call_args
    knn_filter = kwargs["body"]["query"]["knn"]["incident_vector"]["filter"]
    assert knn_filter == {"term": {"service": "payment-service"}}


def test_returns_empty_list_on_search_failure_rather_than_raising():
    client = MagicMock()
    client.indices.exists.return_value = True
    client.search.side_effect = Exception("cluster unreachable")

    retrieval = IncidentRetrieval(client)
    result = retrieval.retrieve_analogues(query_vector=[0.1, 0.2, 0.3])

    assert result == []
