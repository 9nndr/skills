import json
import shlex

import pytest

from conftest import load_script, run_script

SKILL, SCRIPT = "kubectl-cheatsheet", "gen_cheatsheet.py"
m = load_script(SKILL, SCRIPT)


def ctx(**kw):
    base = {
        "namespace": "shop",
        "kind": "deployment",
        "name": "web",
        "container": "app",
        "selector": "app.kubernetes.io/name=web",
        "context": "prod-eu",
        "service_account": "web",
    }
    base.update(kw)
    return base


def test_every_topic_has_commands():
    entries = m.build(ctx())
    assert {e["topic"] for e in entries} == set(m.TOPICS)


def test_context_namespace_and_container_filled():
    for e in m.build(ctx()):
        assert e["command"].startswith("kubectl --context prod-eu ")
    logs = [e["command"] for e in m.build(ctx()) if e["topic"] == "logs"]
    assert any("logs deployment/web -n shop -c app" in c for c in logs)
    assert any("-l app.kubernetes.io/name=web" in c and "--prefix" in c for c in logs)


def test_commands_are_shell_parseable():
    for e in m.build(ctx()):
        shlex.split(e["command"])  # raises on unbalanced quotes


def test_mutating_flags():
    mutating = {e["title"] for e in m.build(ctx()) if e["mutating"]}
    assert "Roll back to the previous revision" in mutating and "Open a shell" in mutating
    assert "Drain a node (evicts pods, respects PDBs)" in mutating
    readonly = [e for e in m.build(ctx()) if not e["mutating"]]
    for e in readonly:
        for verb in (
            " exec ",
            " delete ",
            " drain ",
            " cordon ",
            " rollout undo",
            " rollout restart",
            " debug ",
            " run ",
        ):
            assert verb not in e["command"], e


def test_pod_and_service_kinds():
    pod = m.build(ctx(kind="pod", name="web-0", selector=None))
    assert any("logs pod/web-0 -n shop -c app" in e["command"] for e in pod)
    assert not any(e["topic"] == "rollout" for e in pod)
    svc = m.build(ctx(kind="service", name="web", selector=None))
    assert any("logs pod/POD" in e["command"] for e in svc)
    cj = m.build(ctx(kind="cronjob", name="report", selector=None))
    assert any("port-forward pod/POD" in e["command"] for e in cj)


def test_without_optional_values():
    entries = m.build(
        {
            "namespace": "default",
            "kind": "deployment",
            "name": None,
            "container": None,
            "selector": None,
            "context": None,
        }
    )
    assert all(e["command"].startswith("kubectl ") and "--context" not in e["command"] for e in entries)
    assert any("deployment/NAME" in e["command"] for e in entries)
    assert any("--as=system:serviceaccount:default:SERVICEACCOUNT" in e["command"] for e in entries)


def test_markdown_render():
    entries = m.build(ctx())
    md = m.render_md(entries, ctx(), ["logs", "rollout"])
    assert md.startswith("# kubectl cheatsheet: deployment/web (container app) in namespace shop")
    assert "## Logs:" in md and "## Rollout:" in md and "## Nodes" not in md
    assert "**not read-only**" in md and md.count("```bash") == len(
        [e for e in entries if e["topic"] in ("logs", "rollout")]
    )


def test_cli_md_and_json():
    r = run_script(SKILL, SCRIPT, "-n", "shop", "--name", "web", "-c", "app", "--topics", "logs,events")
    assert r.returncode == 0 and "## Logs" in r.stdout and "## Rollout" not in r.stdout
    j = run_script(SKILL, SCRIPT, "-n", "shop", "--name", "web", "--read-only", "--format", "json")
    data = json.loads(j.stdout)
    assert data["commands"] and not any(c["mutating"] for c in data["commands"])
    assert run_script(SKILL, SCRIPT, "--list-topics").stdout.startswith("overview")


@pytest.mark.parametrize(
    "args",
    [
        ["-n", "bad;rm"],
        ["--name", "Web_App"],
        ["-c", "$(id)"],
        ["--context", "prod eu"],
        ["-l", "app=web;id"],
        ["--topics", "logs,nope"],
        ["--service-account", "x" * 300],
    ],
)
def test_cli_rejects_bad_input(args):
    r = run_script(SKILL, SCRIPT, *args)
    assert r.returncode == 2 and "error" in r.stderr


def test_selector_with_set_based_expression_allowed():
    r = run_script(SKILL, SCRIPT, "-n", "shop", "-l", "tier in (web,api),env!=dev", "--topics", "overview")
    assert r.returncode == 0 and "-l 'tier in (web,api),env!=dev'" in r.stdout
