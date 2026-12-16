import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "rollout-and-rollback", "rollout_check.py"
m = load_script(SKILL, SCRIPT)
R = FIXTURES / "rollout"


def load(name):
    objs, errors = m.load_k8s_objects([str(R / name)])
    assert errors == []
    return objs


def rules_for(findings, obj):
    return {f["rule"] for f in findings if f["object"] == obj}


def test_good_spec_clean():
    assert m.review_spec(load("good.yaml")) == []


def test_bad_spec():
    f = m.review_spec(load("bad.yaml"))
    assert {
        "no-revision-history",
        "readiness-probe-missing",
        "rolling-update-all-unavailable",
        "mutable-image-tag",
        "pdb-blocks-drain",
        "min-ready-seconds",
        "progress-deadline-long",
    } <= rules_for(f, "Deployment/shop/api")
    assert {"recreate-strategy", "single-replica"} <= rules_for(f, "Deployment/shop/single")
    assert "rolling-update-invalid" in rules_for(f, "Deployment/shop/zero")
    assert {"ondelete-strategy", "pdb-missing"} <= rules_for(f, "StatefulSet/shop/db")
    assert "pdb-missing" not in rules_for(f, "Deployment/shop/api")


@pytest.mark.parametrize(
    "value,total,up,expected",
    [
        ("25%", 4, False, 1),
        ("25%", 3, False, 0),
        ("25%", 3, True, 1),
        (2, 5, False, 2),
        ("100%", 4, True, 4),
        (None, 3, True, 0),
    ],
)
def test_int_or_percent(value, total, up, expected):
    assert m._int_or_percent(value, total, up) == expected


def test_selector_matching():
    labels = {"app": "web", "tier": "front"}
    assert m._selector_matches({"matchLabels": {"app": "web"}}, labels)
    assert not m._selector_matches({"matchLabels": {"app": "api"}}, labels)
    assert m._selector_matches({"matchExpressions": [{"key": "tier", "operator": "In", "values": ["front"]}]}, labels)
    assert not m._selector_matches({"matchExpressions": [{"key": "tier", "operator": "DoesNotExist"}]}, labels)
    assert m._selector_matches({"matchExpressions": [{"key": "x", "operator": "NotIn", "values": ["a"]}]}, labels)
    assert not m._selector_matches({}, labels)


def test_pdb_max_unavailable_zero():
    objs = load("good.yaml")
    for _s, o in objs:
        if o["kind"] == "PodDisruptionBudget":
            o["spec"] = {"maxUnavailable": 0, "selector": o["spec"]["selector"]}
    f = m.review_spec(objs)
    assert [x["rule"] for x in f] == ["pdb-blocks-drain"]


def test_single_replica_annotation_opt_out():
    objs = load("bad.yaml")
    for _s, o in objs:
        if o["metadata"]["name"] == "single":
            o["metadata"]["annotations"] = {"kubernetes-skills/single-replica-ok": "true"}
    assert "single-replica" not in rules_for(m.review_spec(objs), "Deployment/shop/single")


@pytest.fixture(scope="module")
def states():
    return {r["object"]: r for r in m.check_status(load("status.json"))}


def test_status_states(states):
    assert states["Deployment/shop/web"]["state"] == "complete"
    assert states["Deployment/shop/web"]["next"] == [] and states["Deployment/shop/web"]["rollback"] is None
    stalled = states["Deployment/shop/api"]
    assert stalled["state"] == "stalled" and stalled["rollback"] == "kubectl rollout undo deployment/api -n shop"
    assert states["Deployment/shop/worker"]["state"] == "progressing"
    assert states["Deployment/shop/worker"]["rollback"] is None
    assert "observed generation" not in " ".join(states["Deployment/shop/worker"]["details"])
    assert "has not observed generation 2" in " ".join(states["Deployment/shop/batch"]["details"])
    assert states["Deployment/shop/canary"]["state"] == "paused"
    assert any("rollout resume" in c for c in states["Deployment/shop/canary"]["next"])
    assert states["Deployment/shop/down"]["state"] == "degraded" and states["Deployment/shop/down"]["rollback"]
    assert states["StatefulSet/shop/db"]["state"] == "progressing"
    assert states["DaemonSet/ops/agent"]["state"] == "complete"


def test_cli():
    assert run_script(SKILL, SCRIPT, "spec", str(R / "good.yaml")).returncode == 0
    bad = run_script(SKILL, SCRIPT, "spec", str(R / "bad.yaml"), "--json")
    assert bad.returncode == 1 and json.loads(bad.stdout)["findings"]
    assert run_script(SKILL, SCRIPT, "spec", str(R / "bad.yaml"), "--fail-on", "critical").returncode == 0
    ign = run_script(SKILL, SCRIPT, "spec", str(R / "bad.yaml"), "--ignore", "pdb-missing")
    assert "pdb-missing" not in ign.stdout
    st = run_script(SKILL, SCRIPT, "status", str(R / "status.json"))
    assert st.returncode == 1 and "rollback (ask first)" in st.stdout
    good = json.loads((R / "status.json").read_text())
    good["items"] = good["items"][:1]
    ok = run_script(SKILL, SCRIPT, "status", "-", "--json", stdin=json.dumps(good))
    assert ok.returncode == 0 and json.loads(ok.stdout)["workloads"][0]["state"] == "complete"
    none = run_script(SKILL, SCRIPT, "status", "-", stdin='{"kind": "List", "items": [{"kind": "Service"}]}')
    assert none.returncode == 2
    assert run_script(SKILL, SCRIPT, "spec", "/nope.yaml").returncode == 2
    assert run_script(SKILL, SCRIPT).returncode == 2
