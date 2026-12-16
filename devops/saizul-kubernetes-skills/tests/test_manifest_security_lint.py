import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "manifest-security-lint", "lint_manifests.py"
m = load_script(SKILL, SCRIPT)
MAN = FIXTURES / "manifests"


def lint_file(name, **kw):
    objs, errors = m.load_k8s_objects([str(MAN / name)])
    assert errors == []
    return m.lint(objs, **kw)


def rules(findings, obj=None, container=None):
    return {
        f["rule"]
        for f in findings
        if (obj is None or f["object"] == obj) and (container is None or f["container"] == container)
    }


def deployment(container=None, pod=None, meta=None):
    c = {"name": "app", "image": "ghcr.io/example/app:1.0.0"}
    c.update(container or {})
    spec = {"containers": [c]}
    spec.update(pod or {})
    md = {"name": "x", "namespace": "ns"}
    md.update(meta or {})
    return {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": md, "spec": {"template": {"spec": spec}}}


def test_good_manifest_is_clean():
    assert lint_file("good.yaml") == []


def test_bad_manifest_finds_everything():
    f = lint_file("bad.yaml")
    dep = "Deployment/default/legacy"
    assert {
        "privileged",
        "dangerous-capability",
        "added-capability",
        "run-as-root",
        "host-port",
        "env-secret-literal",
        "image-mutable-tag",
        "requests-missing",
        "memory-limit-missing",
        "readiness-probe-missing",
        "capabilities-not-dropped",
    } <= rules(f, dep, "app")
    assert {"seccomp-unconfined", "image-mutable-tag", "run-as-non-root-missing", "privilege-escalation"} <= rules(
        f, dep, "sidecar"
    )
    assert {"host-namespace", "host-path-sensitive", "host-path", "namespace-default", "recommended-labels"} <= rules(
        f, dep
    )
    assert "secret-in-manifest" in rules(f, "Secret/default/db")
    assert "service-exposed" in rules(f, "Service/legacy")
    assert "deprecated-api" in rules(f, "Ingress/legacy")
    # privileged containers are not additionally told to set allowPrivilegeEscalation
    assert "privilege-escalation" not in rules(f, dep, "app")


def test_secret_values_never_printed():
    r = run_script(SKILL, SCRIPT, str(MAN / "bad.yaml"))
    r_json = run_script(SKILL, SCRIPT, str(MAN / "bad.yaml"), "--json")
    for out in (r.stdout, r_json.stdout):
        assert "not-a-real-token-value" not in out
        assert "fake-password-for-tests" not in out
        assert "API_TOKEN" in out


def test_sorted_by_severity():
    f = lint_file("bad.yaml")
    order = [m.SEVERITIES.index(x["severity"]) for x in f]
    assert order == sorted(order, reverse=True)
    assert f[0]["severity"] == "critical"


def test_cronjob_and_annotation_ignore():
    f = lint_file("cronjob.yaml")
    r = rules(f)
    assert "deprecated-api" in r
    assert "readonly-rootfs" not in r and "seccomp-missing" not in r  # annotated
    assert "readiness-probe-missing" not in r and "liveness-probe-missing" not in r  # jobs have no probes


def test_list_json_and_sensitive_prefix():
    f = lint_file("list.json")
    assert "host-path-sensitive" in rules(f, "Pod/ops/debug-shell")
    assert "added-capability" in rules(f, "Pod/ops/debug-shell", "shell")
    # restartPolicy Never pod is treated like a job: no probe findings
    assert "readiness-probe-missing" not in rules(f, "Pod/ops/debug-shell")
    assert "readiness-probe-missing" in rules(f, "Deployment/shop/api")


@pytest.mark.parametrize(
    "path,rule",
    [
        ("/", "host-path-sensitive"),
        ("/etc/kubernetes/pki", "host-path-sensitive"),
        ("/run/containerd/containerd.sock", "host-path-sensitive"),
        ("/var/lib/kubelet/pods", "host-path-sensitive"),
        ("/data/cache", "host-path"),
    ],
)
def test_host_paths(path, rule):
    obj = deployment(pod={"volumes": [{"name": "v", "hostPath": {"path": path}}]})
    found = rules(m.check_object(obj))
    assert rule in found
    other = "host-path" if rule == "host-path-sensitive" else "host-path-sensitive"
    assert other not in found


def test_capabilities():
    f = rules(m.check_object(deployment({"securityContext": {"capabilities": {"add": ["CAP_SYS_PTRACE"]}}})))
    assert "dangerous-capability" in f
    f = rules(
        m.check_object(
            deployment({"securityContext": {"capabilities": {"add": ["NET_BIND_SERVICE"], "drop": ["ALL"]}}})
        )
    )
    assert "added-capability" not in f and "capabilities-not-dropped" not in f


def test_run_as_user_and_non_root():
    assert "run-as-non-root-missing" not in rules(
        m.check_object(deployment(pod={"securityContext": {"runAsUser": 1000}}))
    )
    assert "run-as-root" in rules(m.check_object(deployment({"securityContext": {"runAsUser": 0}})))
    pod_level = deployment(
        pod={"securityContext": {"runAsNonRoot": True, "seccompProfile": {"type": "RuntimeDefault"}}}
    )
    found = rules(m.check_object(pod_level))
    assert "run-as-non-root-missing" not in found and "seccomp-missing" not in found


@pytest.mark.parametrize(
    "image,flag",
    [
        ("nginx", True),
        ("nginx:latest", True),
        ("registry.example.com:5000/team/app", True),
        ("registry.example.com:5000/team/app:1.2", False),
        ("nginx@sha256:" + "0" * 64, False),
        ("nginx:1.27", False),
    ],
)
def test_image_tags(image, flag):
    assert ("image-mutable-tag" in rules(m.check_object(deployment({"image": image})))) is flag


def test_env_secret_detection():
    env = [
        {"name": "DB_PASSWORD", "value": "x"},
        {"name": "GITHUB_TOKEN", "valueFrom": {"secretKeyRef": {"name": "s", "key": "k"}}},
        {"name": "PASSWORD_FILE_EMPTY", "value": ""},
        {"name": "LOG_LEVEL", "value": "debug"},
    ]
    f = [x for x in m.check_object(deployment({"env": env})) if x["rule"] == "env-secret-literal"]
    assert len(f) == 1 and "DB_PASSWORD" in f[0]["message"] and "x" not in f[0]["message"].split()


def test_limits_only_count_as_requests():
    c = {"resources": {"limits": {"cpu": "1", "memory": "1Gi"}}}
    found = rules(m.check_object(deployment(c)))
    assert "requests-missing" not in found and "memory-limit-missing" not in found


def test_service_with_source_ranges_ok():
    svc = {
        "kind": "Service",
        "metadata": {"name": "s"},
        "spec": {"type": "LoadBalancer", "loadBalancerSourceRanges": ["10.0.0.0/8"]},
    }
    assert m.check_object(svc) == []
    svc["spec"]["type"] = "NodePort"
    assert rules(m.check_object(svc)) == {"service-exposed"}


def test_removed_apis():
    assert "deprecated-api" in rules(m.check_object({"apiVersion": "policy/v1beta1", "kind": "PodDisruptionBudget"}))
    assert "deprecated-api" not in rules(m.check_object({"apiVersion": "policy/v1", "kind": "PodDisruptionBudget"}))
    # storage.k8s.io/v1beta1 is only removed for CSIStorageCapacity
    assert m.check_object({"apiVersion": "storage.k8s.io/v1beta1", "kind": "StorageClass"}) == []
    ing = [
        x
        for x in m.check_object({"apiVersion": "extensions/v1beta1", "kind": "Ingress"})
        if x["rule"] == "deprecated-api"
    ]
    assert len(ing) == 1 and "networking.k8s.io/v1" in ing[0]["message"]


def test_ephemeral_and_init_containers():
    obj = deployment(
        pod={
            "initContainers": [{"name": "init", "image": "busybox:1.36", "securityContext": {"privileged": True}}],
            "ephemeralContainers": [{"name": "dbg", "image": "busybox"}],
        }
    )
    f = m.check_object(obj)
    assert any(x["rule"] == "privileged" and x["container"] == "init (initContainer)" for x in f)
    assert not any(x["container"] == "init (initContainer)" and x["rule"] == "readiness-probe-missing" for x in f)
    assert any(x["rule"] == "image-mutable-tag" and x["container"] == "dbg (ephemeralContainer)" for x in f)
    assert not any(x["container"] == "dbg (ephemeralContainer)" and x["rule"] == "requests-missing" for x in f)


def test_cli_exit_codes_and_json(tmp_path):
    assert run_script(SKILL, SCRIPT, str(MAN / "good.yaml")).returncode == 0
    bad = run_script(SKILL, SCRIPT, str(MAN / "bad.yaml"), "--json")
    assert bad.returncode == 1
    data = json.loads(bad.stdout)
    assert data["objects"] == 4 and data["summary"]["critical"] >= 3
    lowonly = run_script(
        SKILL, SCRIPT, str(MAN / "list.json"), "--fail-on", "critical", "--ignore", "host-path-sensitive"
    )
    assert lowonly.returncode == 0
    hidden = run_script(SKILL, SCRIPT, str(MAN / "bad.yaml"), "--min-severity", "critical", "--json")
    assert {f["severity"] for f in json.loads(hidden.stdout)["findings"]} == {"critical"}
    broken = tmp_path / "b.yaml"
    broken.write_text("a: &x 1\n")
    assert run_script(SKILL, SCRIPT, str(broken)).returncode == 2
    assert run_script(SKILL, SCRIPT, str(MAN / "good.yaml"), "--ignore", "no-such-rule").returncode == 2
    assert run_script(SKILL, SCRIPT).returncode == 2


def test_cli_stdin_and_list_rules():
    r = run_script(SKILL, SCRIPT, "-", stdin=(MAN / "bad.yaml").read_text())
    assert r.returncode == 1 and "<stdin>" in r.stdout
    lr = run_script(SKILL, SCRIPT, "--list-rules")
    assert lr.returncode == 0 and all(rule in lr.stdout for rule in m.RULES)
    assert set(m.RULES) == set(m.FIXES)
