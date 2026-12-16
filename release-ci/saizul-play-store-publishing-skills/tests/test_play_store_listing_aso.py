import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "play-store-listing-aso", "listing_lint.py"
ll = load_script(SKILL, SCRIPT)


def issues(r, field=None):
    return [f["issue"] for f in r["findings"] if field is None or f["field"] == field]


def test_bad_listing_findings():
    listing = ll.parse_text((FIXTURES / "listing-bad.md").read_text())
    assert listing["title"] == "BEST Expense Tracker FREE #1 App"
    r = ll.lint(listing)
    title = " ".join(issues(r, "title"))
    assert "32 characters (limit 30)" in title
    assert "'BEST'" in title and "'FREE'" in title and "'#1'" in title
    assert "ALL CAPS word 'BEST'" in title
    short = " ".join(issues(r, "short_description"))
    assert "No.1" in short and "Download now" in short and "repeated special characters" in short
    full = " ".join(issues(r, "full_description"))
    assert "testimonial" in full and "keyword stuffing: 'expense'" in full and "{support_email}" in full


def test_good_listing_is_clean():
    listing = ll.parse_text((FIXTURES / "listing-good.json").read_text())
    r = ll.lint(listing, keywords=["expense tracker", "budget"], brand=["MyTaka"])
    assert [f for f in r["findings"] if f["severity"] != "info"] == []
    assert r["keyword_coverage"]["expense tracker"]["title"] is True
    assert any("'budget' not used" in i for i in issues(r))


def test_bangla_promo_terms_and_emoji():
    r = ll.lint({"title": "সেরা হিসাব অ্যাপ", "short_description": "ফ্রি তে হিসাব রাখুন \U0001f600", "full_description": "x"})
    text = " ".join(issues(r))
    assert "'সেরা'" in text and "'ফ্রি'" in text and "emoji" in text


def test_brand_allowlist():
    r = ll.lint(
        {"title": "TOPUP BD: Mobile Recharge", "short_description": "Recharge any number.", "full_description": "x"}
    )
    assert any("TOPUP" in i for i in issues(r))
    r = ll.lint(
        {"title": "TOPUP BD: Mobile Recharge", "short_description": "Recharge any number.", "full_description": "x"},
        brand=["TOPUP"],
    )
    assert not any("TOPUP" in i for i in issues(r))


def test_missing_and_too_long():
    r = ll.lint({"title": "", "short_description": "a" * 81, "full_description": "b " * 2001})
    text = " ".join(issues(r))
    assert "missing" in text and "81 characters (limit 80)" in text and "(limit 4000)" in text


def test_inline_sections():
    listing = ll.parse_text(
        "Title: Foo Notes\nShort description: Simple notes.\nFull description:\nLine one\nLine two\n"
    )
    assert listing == {
        "title": "Foo Notes",
        "short_description": "Simple notes.",
        "full_description": "Line one\nLine two",
    }


def test_cli():
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "listing-bad.md"))
    assert r.returncode == 1 and "[ERROR] title" in r.stdout
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "listing-good.json"), "--json", "--keywords", "expense tracker")
    assert r.returncode == 0
    assert json.loads(r.stdout)["lengths"]["title"] == {"chars": 23, "limit": 30}
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "listing-good.json"), "--keywords", "offline,budget")
    assert "offline: short_description, full_description" in r.stdout and "budget: none" in r.stdout
    assert run_script(SKILL, SCRIPT, "nope.md").returncode == 2
