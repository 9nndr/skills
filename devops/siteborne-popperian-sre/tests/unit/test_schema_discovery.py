import pytest
from unittest.mock import MagicMock
from popperian_sre.schema_discovery import SchemaDiscovery


def test_discover_indexes_filters_out_hidden_system_indexes():
    client = MagicMock()
    client.cat.indices.return_value = [
        {"index": "traces-2026.08"},
        {"index": ".opendistro_security"},
        {"index": "logs-2026.08"},
    ]

    discovery = SchemaDiscovery(client)
    result = discovery.discover_indexes()

    assert result == ["traces-2026.08", "logs-2026.08"]


def test_discover_indexes_returns_empty_list_on_failure():
    client = MagicMock()
    client.cat.indices.side_effect = Exception("connection refused")

    discovery = SchemaDiscovery(client)
    assert discovery.discover_indexes() == []


def test_get_mappings_returns_raw_mapping():
    client = MagicMock()
    client.indices.get_mapping.return_value = {"traces-2026.08": {"mappings": {"properties": {}}}}

    discovery = SchemaDiscovery(client)
    result = discovery.get_mappings("traces-2026.08")

    assert result == {"traces-2026.08": {"mappings": {"properties": {}}}}


def test_get_mappings_returns_empty_dict_on_failure():
    client = MagicMock()
    client.indices.get_mapping.side_effect = Exception("index not found")

    discovery = SchemaDiscovery(client)
    assert discovery.get_mappings("nonexistent") == {}


def test_get_available_signals_detects_each_signal_type():
    client = MagicMock()
    client.cat.indices.return_value = [
        {"index": "logs-2026.08"},
        {"index": "traces-2026.08"},
        {"index": "metrics-2026.08"},
        {"index": "deployments-2026.08"},
    ]

    discovery = SchemaDiscovery(client)
    signals = discovery.get_available_signals()

    assert signals == {"logs": True, "traces": True, "metrics": True, "deployments": True}


def test_get_available_signals_all_false_when_cluster_is_empty():
    client = MagicMock()
    client.cat.indices.return_value = []

    discovery = SchemaDiscovery(client)
    signals = discovery.get_available_signals()

    assert signals == {"logs": False, "traces": False, "metrics": False, "deployments": False}


def test_get_available_signals_recognizes_otel_trace_indexes():
    # Real OTel deployments commonly name trace indexes otel-v1-apm-span-* rather
    # than containing the literal substring "trace".
    client = MagicMock()
    client.cat.indices.return_value = [{"index": "otel-v1-apm-span-000001"}]

    discovery = SchemaDiscovery(client)
    signals = discovery.get_available_signals()

    assert signals["traces"] is True
