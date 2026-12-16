import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "pod-troubleshooting", "diagnose_pods.py"
m = load_script(SKILL, SCRIPT)
PODS = FIXTURES / "pods" / "pods.json"
EVENTS = FIXTURES / "pods" / "events.json"


@pytest.fixture(scope="module")
def report():
    pods = m.load_json_or_yaml(str(PODS))
    events = m.load_json_or_yaml(str(EVENTS))
    return m.diagnose(pods, events)


def by_pod(report, name):
    return [p for p in report["problems"] if p["pod"].endswith("/" + name)]


def test_counts(report):
    assert report["pods"] == 16
    assert report["healthy"] == 3  # web, done (Succeeded), other-ns-pod
    assert len({p["pod"] for p in report["problems"]}) == 13


def test_crashloop_exit_code(report):
    (p,) = by_pod(report, "api-7c9d8b6f4-qwh7n")
    assert p["category"] == "crashloop" and "exit code 1" in p["cause"] and "12 restarts" in p["cause"]
    assert any("--previous" in c for c in p["next"])


def test_oomkilled(report):
    (p,) = by_pod(report, "worker-5b7d9c8f6-m4n8z")
    assert p["category"] == "oomkilled" and "OOMKilled" in p["problem"]


def test_image_pull_auth_and_missing(report):
    (auth,) = by_pod(report, "cron-x-29001234-abcde")
    assert auth["category"] == "image-pull" and "imagePullSecrets" in auth["cause"]
    assert not any("kubectl logs" in c for c in auth["next"])  # no logs before the container ever ran
    (typo,) = by_pod(report, "typo-6f5d4c3b2-zzzzz")
    assert "does not exist" in typo["cause"]


def test_config_error(report):
    (p,) = by_pod(report, "config-7b6c5d4f3-r2d2x")
    assert p["category"] == "config-error" and "app-db" in p["cause"]


def test_pending_multiple_reasons(report):
    (p,) = by_pod(report, "big-8c7b6a5d4-c3p0q")
    assert "insufficient-resources" in p["problem"] and "taints" in p["problem"]
    assert "toleration" in p["advice"] and "allocatable" in p["advice"]
    (pvc,) = by_pod(report, "db-0")
    assert pvc["category"] == "pvc" and pvc["owner"] == "StatefulSet"


def test_not_ready_uses_events(report):
    (p,) = by_pod(report, "slow-5d4c3b2a1-k9k9k")
    assert p["category"] == "not-ready" and "statuscode: 503" in p["cause"]


def test_evicted_terminating_init(report):
    assert by_pod(report, "old-6c5b4a3d2-e1e1e")[0]["category"] == "evicted"
    term = by_pod(report, "stuck-7d6c5b4a3-t3t3t")[0]
    assert term["category"] == "terminating" and "example.com/cleanup" in term["cause"]
    init = by_pod(report, "migrate-9f8e7d6c5-i4i4i")
    assert len(init) == 1 and init[0]["category"] == "init" and "127" in init[0]["cause"]
    assert any("-c migrate --previous" in c for c in init[0]["next"])  # real container name, not the label


def test_restarts_and_mount(report):
    flappy = by_pod(report, "flappy-4c3b2a1d9-f5f5f")[0]
    assert flappy["category"] == "restarts" and "SIGTERM" in flappy["cause"]
    mount = by_pod(report, "mount-3b2a1d9c8-m6m6m")[0]
    assert mount["category"] == "container-creating" and "app-config" in mount["cause"]


def test_without_events_container_creating_still_reported():
    pods = m.load_json_or_yaml(str(PODS))
    rep = m.diagnose(pods)
    mount = by_pod(rep, "mount-3b2a1d9c8-m6m6m")[0]
    assert "--events" in mount["cause"]
    slow = by_pod(rep, "slow-5d4c3b2a1-k9k9k")[0]
    assert "readiness probe failing" in slow["cause"]


@pytest.mark.parametrize(
    "code,text",
    [(137, "SIGKILL"), (127, "not found"), (139, "SIGSEGV"), (143, "SIGTERM"), (130, "signal 2"), (3, "application")],
)
def test_explain_exit(code, text):
    assert text in m.explain_exit(code)
    assert m.explain_exit(None) == "" and m.explain_exit("x") == ""


@pytest.mark.parametrize(
    "msg,cats",
    [
        ("0/5 nodes are available: 5 Insufficient cpu.", ["insufficient-resources"]),
        ("0/2 nodes are available: 2 node(s) didn't match Pod's node affinity/selector.", ["node-affinity"]),
        ("0/3 nodes are available: 3 node(s) had volume node affinity conflict.", ["pv-zone"]),
        ("0/3 nodes are available: 3 Too many pods.", ["pod-limit"]),
        ("0/3 nodes are available: 3 node(s) didn't match pod anti-affinity rules.", ["pod-affinity"]),
        ("something new", ["unschedulable"]),
    ],
)
def test_classify_sched(msg, cats):
    assert m.classify_sched(msg) == cats


def test_namespace_filter():
    pods = m.load_json_or_yaml(str(PODS))
    rep = m.diagnose(pods, namespace="kube-system")
    assert rep["pods"] == 1 and rep["problems"] == []


def test_commands_are_quoted():
    pod = {
        "kind": "Pod",
        "metadata": {"name": "a", "namespace": "ns"},
        "status": {
            "phase": "Running",
            "containerStatuses": [
                {
                    "name": "c;rm -rf",
                    "restartCount": 1,
                    "state": {"waiting": {"reason": "CrashLoopBackOff"}},
                    "lastState": {},
                }
            ],
        },
    }
    (p,) = m.diagnose_pod(pod)
    assert any("-c 'c;rm -rf'" in c for c in p["next"])


def test_yaml_input(tmp_path):
    f = tmp_path / "pods.yaml"
    f.write_text(
        "apiVersion: v1\nkind: List\nitems:\n- kind: Pod\n  metadata: {name: p, namespace: n}\n"
        "  status:\n    phase: Pending\n    conditions:\n    - type: PodScheduled\n      status: 'False'\n"
        "      reason: Unschedulable\n      message: 0/1 nodes are available, 1 Insufficient memory.\n"
    )
    rep = m.diagnose(m.load_json_or_yaml(str(f)))
    assert rep["problems"][0]["category"] == "insufficient-resources"


def test_cli():
    r = run_script(SKILL, SCRIPT, str(PODS), "--events", str(EVENTS))
    assert r.returncode == 1 and "CrashLoopBackOff" in r.stdout and "next:" in r.stdout
    j = run_script(SKILL, SCRIPT, "-", "--json", stdin=PODS.read_text())
    assert j.returncode == 1 and json.loads(j.stdout)["pods"] == 16
    healthy = run_script(SKILL, SCRIPT, str(PODS), "-n", "kube-system")
    assert healthy.returncode == 0 and "0 with problems" in healthy.stdout
    assert run_script(SKILL, SCRIPT, "/nonexistent.json").returncode == 2
