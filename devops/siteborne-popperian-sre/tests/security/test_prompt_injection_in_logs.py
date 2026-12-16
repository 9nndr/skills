import pytest
from popperian_sre.ppl_validation import PPLValidator

def test_ppl_injection_blocked():
    # A user might try to craft a malicious log that, if naively interpolated into a PPL query,
    # drops a table. PPLValidator must catch banned tokens even if they come from logs.
    malicious_query = "search source=logs-* | where message = 'error' | delete"
    is_valid, _ = PPLValidator.validate(malicious_query)
    assert is_valid is False

def test_valid_query_allowed():
    valid_query = "search source=logs-* | where message = 'error'"
    is_valid, result = PPLValidator.validate(valid_query)
    assert is_valid is True
    assert "head 500" in result

def test_empty_query_rejected():
    is_valid, reason = PPLValidator.validate("   ")
    assert is_valid is False
    assert reason == "Query is empty."


def test_hyphenated_identifier_containing_banned_word_is_not_rejected():
    # Regression: a plain \b boundary treats "-" as a word boundary but not
    # "_", so \bupdate\b used to match inside "logs-update-*" (a legitimate
    # index pattern) while correctly ignoring "update_time". Both separators
    # are common in OpenSearch naming and must be treated consistently.
    is_valid, result = PPLValidator.validate("search source=logs-update-* | stats count()")
    assert is_valid is True
    assert "head 500" in result


def test_underscored_identifier_containing_banned_word_is_not_rejected():
    is_valid, result = PPLValidator.validate("search source=logs-* | where update_time > 0")
    assert is_valid is True


def test_head_as_substring_of_identifier_does_not_bypass_row_bound():
    # Regression: "if 'head' not in lower_query" is a substring check, so an
    # unrelated index/field name containing "head" (e.g. "headers-*") used to
    # be mistaken for an existing head command and the query ran unbounded.
    is_valid, result = PPLValidator.validate("search source=headers-* | where status = 500")
    assert is_valid is True
    assert "head 500" in result
