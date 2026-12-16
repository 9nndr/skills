import datetime as dt
import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "play-closed-testing", "closed_test_tracker.py"
ct = load_script(SKILL, SCRIPT)
CSV = str(FIXTURES / "testers.csv")


def rows():
    return ct.read_csv(CSV)


def test_not_met_yet_with_earliest_date():
    r = ct.analyse(rows(), dt.date(2026, 12, 20))
    assert r["active_testers"] == 12
    assert r["qualified_testers"] == 10
    assert r["requirement_met"] is False
    assert r["earliest_apply_date"] == "2026-12-23"
    assert r["testers_still_needed"] == 0
    assert "add 3 more" in r["buffer_advice"]


def test_problems_reported():
    r = ct.analyse(rows(), dt.date(2026, 12, 20))
    text = " ".join(r["problems"])
    assert "duplicate tester tester01@example.com" in text
    assert "invalid email" in text
    assert "tester14@example.com has no opt-in date" in text


def test_left_tester_does_not_count():
    r = ct.analyse(rows(), dt.date(2026, 12, 20))
    left = next(t for t in r["testers"] if t["email"] == "tester13@example.com")
    assert left["status"] == "left" and left["days_opted_in"] == 9


def test_met_on_day_fourteen():
    r = ct.analyse(rows(), dt.date(2026, 12, 23))
    assert r["requirement_met"] and r["qualified_testers"] == 12 and r["earliest_apply_date"] == "2026-12-23"


def test_too_few_testers():
    data = [{"email": f"t{i}@example.com", "joined": "2026-12-01", "left": ""} for i in range(5)]
    r = ct.analyse(data, dt.date(2026, 12, 10))
    assert r["testers_still_needed"] == 7
    assert r["earliest_apply_date"] == "2026-12-24"


def test_custom_thresholds():
    data = [{"email": f"t{i}@example.com", "joined": "2026-12-01", "left": ""} for i in range(20)]
    r = ct.analyse(data, dt.date(2026, 12, 15), required=20, days=14)
    assert r["requirement_met"]
    r = ct.analyse(data, dt.date(2026, 12, 14), required=20, days=14)
    assert not r["requirement_met"] and r["earliest_apply_date"] == "2026-12-15"


def test_date_parsing():
    assert ct.parse_date("2026-12-01") == dt.date(2026, 12, 1)
    assert ct.parse_date("01/12/2026") == dt.date(2026, 12, 1)
    assert ct.parse_date("২০২৬-১২-০১") == dt.date(2026, 12, 1)
    assert ct.parse_date("2026-12-01T10:00:00") == dt.date(2026, 12, 1)
    assert ct.parse_date("") is None


def test_cli_exit_codes_and_json():
    r = run_script(SKILL, SCRIPT, CSV, "--today", "2026-12-20", "--json")
    assert r.returncode == 1
    assert json.loads(r.stdout)["qualified_testers"] == 10
    r = run_script(SKILL, SCRIPT, CSV, "--today", "2026-12-23")
    assert r.returncode == 0 and "Requirement MET" in r.stdout and "| tester01@example.com |" in r.stdout


def test_cli_errors():
    assert run_script(SKILL, SCRIPT, "missing.csv").returncode == 2
    r = run_script(SKILL, SCRIPT, "-", stdin="name,phone\nx,1\n")
    assert r.returncode == 2 and "email" in r.stderr
