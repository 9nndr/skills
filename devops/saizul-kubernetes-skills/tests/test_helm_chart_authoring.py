import json
import shutil

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "helm-chart-authoring", "chart_lint.py"
m = load_script(SKILL, SCRIPT)
HELM = FIXTURES / "helm"


def rules(findings):
    return {f["rule"] for f in findings}


@pytest.fixture
def web(tmp_path):
    dst = tmp_path / "web"
    shutil.copytree(HELM / "web", dst)
    return dst


def test_good_chart_clean():
    findings, errors = m.check_chart(HELM / "web")
    assert errors == [] and findings == []


def test_legacy_chart():
    findings, errors = m.check_chart(HELM / "legacy")
    assert errors == []
    assert {
        "chart-api-version",
        "chart-name",
        "chart-dir-name",
        "chart-version",
        "app-version-unquoted",
        "chart-description",
        "chart-lock-missing",
        "dependency-unpinned",
        "values-default-secret",
        "schema-missing",
        "fullname-not-truncated",
        "notes-missing",
        "hardcoded-namespace",
        "hardcoded-image",
        "values-undefined",
        "toyaml-without-indent",
        "lookup-used",
        "deprecated-api",
        "labels-missing",
        "resources-not-configurable",
        "values-unused",
    } <= rules(findings)


def test_unquoted_app_version_uses_raw_text():
    findings, _ = m.check_chart(HELM / "legacy")
    (f,) = [x for x in findings if x["rule"] == "app-version-unquoted"]
    assert "2.10" in f["message"] and '"2.10"' in f["fix"]


def test_secret_values_not_printed():
    out = run_script(SKILL, SCRIPT, str(HELM / "legacy"), "--json").stdout
    assert "hunter2-fake" not in out and "fake-key-for-tests" not in out
    msgs = [f["message"] for f in json.loads(out)["findings"] if f["rule"] == "values-default-secret"]
    assert sorted(msgs)[0].startswith("adminPassword") and len(msgs) == 2


def test_guarded_and_reference_values_not_flagged():
    findings, _ = m.check_chart(HELM / "legacy")
    undefined = [f["message"] for f in findings if f["rule"] == "values-undefined"]
    assert any(".Values.mode" in x for x in undefined)
    assert not any("features" in x for x in undefined)  # guarded with | default
    assert not any("redis" in f["message"] for f in findings if f["rule"] == "values-unused")  # dependency values


def test_line_numbers():
    findings, _ = m.check_chart(HELM / "legacy")
    ns = next(f for f in findings if f["rule"] == "hardcoded-namespace")
    assert ns["file"] == "templates/deployment.yaml" and ns["line"] == 5


def test_invalid_schema_and_semver(web):
    (web / "values.schema.json").write_text("{not json")
    text = (web / "Chart.yaml").read_text().replace("version: 0.3.1", "version: 0.3.1-rc.1+build.5")
    (web / "Chart.yaml").write_text(text)
    findings, _ = m.check_chart(web)
    assert rules(findings) == {"schema-invalid"}


def test_whole_values_passthrough_disables_unused(web):
    (web / "values.yaml").write_text((web / "values.yaml").read_text() + "extra: 1\n")
    assert "values-unused" in rules(m.check_chart(web)[0])
    (web / "templates" / "cm.yaml").write_text("data:\n  all: {{ toYaml .Values | nindent 4 }}\n")
    assert "values-unused" not in rules(m.check_chart(web)[0])


def test_library_chart_without_templates(tmp_path):
    lib = tmp_path / "lib"
    lib.mkdir()
    (lib / "Chart.yaml").write_text(
        'apiVersion: v2\nname: lib\nversion: 1.0.0\ntype: library\ndescription: x\nappVersion: "1"\n'
    )
    (lib / "values.yaml").write_text("{}\n")
    assert rules(m.check_chart(lib)[0]) == {"schema-missing"}


def test_unparseable_values_is_info(web):
    (web / "values.yaml").write_text("base: &b {a: 1}\nother: *b\n")
    findings, _ = m.check_chart(web)
    assert "values-unparsed" in rules(findings) and "values-undefined" not in rules(findings)


def test_not_a_chart(tmp_path):
    findings, errors = m.check_chart(tmp_path)
    assert findings == [] and "no Chart.yaml" in errors[0]


def test_cli():
    assert run_script(SKILL, SCRIPT, str(HELM / "web")).returncode == 0
    bad = run_script(SKILL, SCRIPT, str(HELM / "legacy"))
    assert bad.returncode == 1 and "fix:" in bad.stdout
    crit = run_script(SKILL, SCRIPT, str(HELM / "legacy"), "--fail-on", "critical")
    assert crit.returncode == 0
    only = run_script(SKILL, SCRIPT, str(HELM / "legacy"), "--min-severity", "high", "--json")
    assert {f["severity"] for f in json.loads(only.stdout)["findings"]} == {"high"}
    ign = run_script(SKILL, SCRIPT, str(HELM / "legacy"), "--ignore", "values-default-secret", "--json")
    assert "values-default-secret" not in ign.stdout
    assert run_script(SKILL, SCRIPT, "/nonexistent-chart").returncode == 2
    assert run_script(SKILL, SCRIPT, str(HELM)).returncode == 2
