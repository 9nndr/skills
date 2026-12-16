import pytest
from popperian_sre.redaction import Redactor

def test_password_redaction():
    log = 'User login failed. password="SuperSecretPassword123" attempt=4'
    redacted = Redactor.redact_string(log)
    assert 'SuperSecretPassword123' not in redacted
    assert 'password="[REDACTED]"' in redacted

def test_dict_redaction():
    data = {
        "user": "test_user",
        "email": "test@example.com",
        "meta": {
            "api_key": "sk-1234567890abcdef"
        }
    }
    redacted = Redactor.redact_dict(data)
    assert redacted["email"] != "test@example.com"
    assert redacted["meta"]["api_key"] == '"[REDACTED]"'

def test_redact_string_does_not_raise_on_non_matching_input():
    # Regression: the email pattern has no capture groups, so applying a
    # \1-referencing replacement template to it used to raise
    # re.PatternError on every call, matching or not.
    assert Redactor.redact_string("no secrets in this line") == "no secrets in this line"

def test_redact_dict_recurses_into_nested_lists():
    data = {"datarows": [["checkout-service", 'password="hunter2"']]}
    redacted = Redactor.redact_dict(data)
    assert redacted["datarows"][0][0] == "checkout-service"
    assert "hunter2" not in redacted["datarows"][0][1]

def test_redaction_covers_secrets_containing_slash_and_equals_padding():
    # Regression: the value charset excluded "/" and "=", both common in
    # base64/JWT-shaped secrets, so redaction silently stopped partway through
    # the secret and left the remainder exposed in the output.
    log = 'auth_header: token="abc/def+ghi==" status=200'
    redacted = Redactor.redact_string(log)
    assert "abc/def+ghi==" not in redacted
    assert "def+ghi==" not in redacted


def test_redact_dict_passes_through_non_string_values_unchanged():
    # Numbers, booleans, and None (e.g. duration_ms, cpu_usage_percent) aren't
    # strings and have nothing to redact -- they must survive untouched.
    data = {"duration_ms": 5123, "healthy": True, "note": None}
    redacted = Redactor.redact_dict(data)
    assert redacted == {"duration_ms": 5123, "healthy": True, "note": None}
