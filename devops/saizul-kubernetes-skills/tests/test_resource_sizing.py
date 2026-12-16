import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "resource-sizing", "size_resources.py"
m = load_script(SKILL, SCRIPT)
U = FIXTURES / "usage"


@pytest.mark.parametrize(
    "value,cores",
    [("250m", 0.25), ("1", 1.0), ("0.5", 0.5), ("1500m", 1.5), ("100000u", 0.1), ("250000000n", 0.25), (2, 2.0)],
)
def test_parse_cpu(value, cores):
    assert m.parse_cpu(value) == pytest.approx(cores)


@pytest.mark.parametrize(
    "value,nbytes",
    [("128Mi", 128 * 2**20), ("1Gi", 2**30), ("500M", 500e6), ("1e9", 1e9), ("1024", 1024), ("64Ki", 65536)],
)
def test_parse_mem(value, nbytes):
    assert m.parse_mem(value) == pytest.approx(nbytes)


def test_bad_quantities():
    for bad in ("", None, "12Q", "abc"):
        with pytest.raises(ValueError):
            m.parse_mem(bad)
    with pytest.raises(ValueError):
        m.parse_cpu("")


def test_formatting_rounds_up():
    assert m.fmt_cpu(0.0001) == "10m" and m.fmt_cpu(0.101) == "110m" and m.fmt_cpu(2.0) == "2"
    assert m.fmt_mem(1) == "16Mi" and m.fmt_mem(200 * 2**20) == "208Mi" and m.fmt_mem(2**30) == "1Gi"


def test_percentile():
    assert m.percentile([1, 2, 3, 4, 5], 0.5) == 3
    assert m.percentile([1, 2], 0.95) == pytest.approx(1.95)
    assert m.percentile([], 0.9) == 0.0


@pytest.mark.parametrize(
    "pod,known,wl",
    [
        ("web-6d8f7c9b5-x2k4p", (), "web"),
        ("db-0", (), "db"),
        ("node-exporter-hb7kd", (), "node-exporter"),
        ("node-exporter-hb7kd", ("node-exporter",), "node-exporter"),
        ("api-v2-6d8f7c9b5-x2k4p", ("api", "api-v2"), "api-v2"),
        ("standalone", (), "standalone"),
    ],
)
def test_workload_of(pod, known, wl):
    assert m.workload_of(pod, known) == wl


def test_parse_usage_formats():
    plain = m.parse_usage((U / "top.txt").read_text(), "shop")
    assert len(plain) == 5 and plain[0]["namespace"] == "shop" and plain[0]["cpu"] == pytest.approx(0.045)
    allns = m.parse_usage((U / "top-all.txt").read_text())
    assert len(allns) == 140 and {s["namespace"] for s in allns} == {"shop"}
    csv_rows = m.parse_usage((U / "usage.csv").read_text())
    assert len(csv_rows) == 3 and csv_rows[1]["cpu"] == pytest.approx(0.07)


def test_qos_class():
    assert m.qos_class([({}, {})]) == "BestEffort"
    assert m.qos_class([({"cpu": "1", "memory": "1Gi"}, {"cpu": "1000m", "memory": "1024Mi"})]) == "Guaranteed"
    assert m.qos_class([({"cpu": "1"}, {"memory": "1Gi"})]) == "Burstable"
    assert m.qos_class([({"cpu": "1", "memory": "1Gi"}, {"cpu": "1", "memory": "1Gi"}), ({}, {})]) == "Burstable"


@pytest.fixture(scope="module")
def rows():
    objs, errors = m.load_k8s_objects([str(U / "workloads.yaml")])
    assert errors == []
    samples = m.parse_usage((U / "top-all.txt").read_text())
    return {(r["workload"], r["container"]): r for r in m.recommend(samples, m.current_resources(objs))}


def test_under_provisioned_worker(rows):
    r = rows[("worker", "worker")]
    assert {"cpu-under-provisioned", "memory-under-provisioned", "oom-risk"} <= set(r["flags"])
    assert m.parse_cpu(r["recommended"]["requests"]["cpu"]) > 1.0
    assert r["recommended"]["limits"]["memory"] == r["recommended"]["requests"]["memory"]
    assert "cpu" not in r["recommended"]["limits"]


def test_over_provisioned_web(rows):
    r = rows[("web", "app")]
    assert {"cpu-over-provisioned", "memory-over-provisioned"} <= set(r["flags"])
    assert r["usage"]["pods"] == 2 and r["usage"]["samples"] == 40


def test_missing_requests_and_daemonset_grouping(rows):
    assert {"missing-cpu-request", "missing-memory-request", "missing-memory-limit"} <= set(
        rows[("db", "postgres")]["flags"]
    )
    ne = rows[("node-exporter", "exporter")]
    assert ne["usage"]["pods"] == 1 and "cpu-limit-ratio-high" in ne["flags"]
    assert "oom-risk" not in rows[("web", "nginx")]["flags"]


def test_options_headroom_and_cpu_limit():
    samples = [{"namespace": "n", "pod": "a-0", "container": "c", "cpu": 0.1, "memory": 100 * 2**20}] * 12
    (r,) = m.recommend(samples, {}, headroom=0.5, cpu_limit="2", mem_limit_ratio=1.5)
    assert r["recommended"]["requests"] == {"cpu": "150m", "memory": "160Mi"}
    assert r["recommended"]["limits"] == {"memory": "240Mi", "cpu": "300m"}
    (few,) = m.recommend(samples[:3], {})
    assert "few-samples" in few["flags"]


def test_patch_yaml(rows):
    text = m.patch_yaml(rows[("worker", "worker")])
    assert text.startswith("# shop/worker container worker\nresources:\n  requests:\n    cpu: ")


def test_cli(tmp_path):
    r = run_script(SKILL, SCRIPT, "--usage", str(U / "top-all.txt"), str(U / "workloads.yaml"))
    assert r.returncode == 1 and "Suggested patches" in r.stdout and "QoS classes" in r.stdout
    j = run_script(
        SKILL, SCRIPT, "--usage", str(U / "top.txt"), "--namespace", "shop", str(U / "workloads.yaml"), "--json"
    )
    data = json.loads(j.stdout)
    assert data["qos"]["shop/db"] == "BestEffort" and data["containers"]
    check = run_script(SKILL, SCRIPT, "--check", str(U / "workloads.yaml"))
    assert check.returncode == 1 and "recommended" not in check.stdout
    ok = tmp_path / "ok.yaml"
    ok.write_text(
        "kind: Deployment\nmetadata: {name: a, namespace: n}\nspec:\n  template:\n    spec:\n      containers:\n"
        "      - name: c\n        resources: {requests: {cpu: 100m, memory: 64Mi}, limits: {memory: 64Mi}}\n"
    )
    assert run_script(SKILL, SCRIPT, "--check", str(ok)).returncode == 0
    usage = tmp_path / "u.csv"
    usage.write_text("namespace,pod,container,cpu,memory\n" + "n,a-0,c,500m,30Mi\n" * 12)
    strict = run_script(SKILL, SCRIPT, "--usage", str(usage), str(ok), "--strict")
    assert strict.returncode == 1  # cpu under-provisioned
    assert run_script(SKILL, SCRIPT, str(ok)).returncode == 2  # needs --usage or --check
    assert run_script(SKILL, SCRIPT, "--usage", str(tmp_path / "missing.txt")).returncode == 2
    empty = tmp_path / "empty.txt"
    empty.write_text("POD NAME CPU(cores) MEMORY(bytes)\n")
    assert run_script(SKILL, SCRIPT, "--usage", str(empty)).returncode == 2
    assert run_script(SKILL, SCRIPT, "--usage", str(usage), "--cpu-limit", "lots").returncode == 2
