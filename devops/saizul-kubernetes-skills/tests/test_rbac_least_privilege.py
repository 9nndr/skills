import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "rbac-least-privilege", "rbac_audit.py"
m = load_script(SKILL, SCRIPT)
RB = FIXTURES / "rbac"


def audit(name, **kw):
    objs, errors = m.load_k8s_objects([str(RB / name)])
    assert errors == []
    return m.audit(objs, **kw)


def rule_ids(rules, cluster=False):
    return {r for r, _s, _m in m.rule_findings(rules, cluster)}


def test_good_is_clean_and_system_roles_skipped():
    rep = audit("good.yaml")
    assert rep["findings"] == [] and rep["roles"] == 2 and rep["unbound_roles"] == []
    rep_sys = audit("good.yaml", include_system=True)
    assert any(f["object"] == "ClusterRole/system:controller:example" for f in rep_sys["findings"])


def test_bad_findings():
    rep = audit("bad.yaml")
    got = {(f["rule"], f["object"]) for f in rep["findings"]}
    assert ("full-wildcard", "ClusterRole/ci-deployer") in got
    assert ("cluster-binding-for-sa", "ClusterRoleBinding/ci-deployer") in got
    assert ("pods-exec", "Role/shop/app-reader") in got
    assert ("secrets-read", "Role/shop/app-reader") in got
    assert ("default-sa-bound", "RoleBinding/shop/app-reader") in got
    assert ("broad-subject", "ClusterRoleBinding/everyone-view") in got
    assert ("binds-powerful-role", "ClusterRoleBinding/oncall-admin") in got
    for rule in ("privilege-escalation-verb", "token-create", "nodes-proxy", "webhook-write", "rbac-write"):
        assert (rule, "ClusterRole/operator") in got, rule
    assert ("workload-write", "ClusterRole/deploy-anything") in got
    assert rep["unbound_roles"] == ["ClusterRole/deploy-anything", "ClusterRole/operator"]


def test_subjects_attached_and_filter():
    rep = audit("bad.yaml")
    fw = next(f for f in rep["findings"] if f["rule"] == "full-wildcard")
    assert fw["subjects"] == ["ServiceAccount:ci/deployer"] and fw["severity"] == "critical"
    only = audit("bad.yaml", subject="ServiceAccount:shop/default")
    assert only["findings"] and all("ServiceAccount:shop/default" in f["subjects"] for f in only["findings"])


def test_namespaced_secret_read_is_medium_cluster_is_high():
    rules = [{"apiGroups": [""], "resources": ["secrets"], "verbs": ["list"]}]
    assert [s for r, s, _ in m.rule_findings(rules, False) if r == "secrets-read"] == ["medium"]
    assert [s for r, s, _ in m.rule_findings(rules, True) if r == "secrets-read"] == ["high"]


def test_resource_names_limit_secret_read():
    rules = [{"apiGroups": [""], "resources": ["secrets"], "resourceNames": ["tls"], "verbs": ["get"]}]
    assert rule_ids(rules) == set()


@pytest.mark.parametrize(
    "rule,expected",
    [
        # get on every core resource includes secrets, pods/exec (websocket exec) and nodes/proxy
        (
            {"apiGroups": [""], "resources": ["*"], "verbs": ["get"]},
            {"wildcard-resources", "secrets-read", "pods-exec", "pods-portforward", "nodes-proxy"},
        ),
        ({"apiGroups": ["apps"], "resources": ["deployments"], "verbs": ["*"]}, {"wildcard-verbs", "workload-write"}),
        ({"apiGroups": ["*"], "resources": ["pods"], "verbs": ["get"]}, {"wildcard-api-groups"}),
        ({"apiGroups": [""], "resources": ["pods/portforward"], "verbs": ["create"]}, {"pods-portforward"}),
        ({"apiGroups": [""], "resources": ["persistentvolumes"], "verbs": ["create"]}, {"pv-write"}),
        (
            {
                "apiGroups": ["certificates.k8s.io"],
                "resources": ["certificatesigningrequests/approval"],
                "verbs": ["update"],
            },
            {"csr-approve"},
        ),
        ({"nonResourceURLs": ["*"], "verbs": ["get"]}, {"wildcard-nonresource"}),
        ({"nonResourceURLs": ["/healthz"], "verbs": ["get"]}, set()),
        ({"apiGroups": [""], "resources": ["pods", "pods/log"], "verbs": ["get", "list", "watch"]}, set()),
        (
            {"apiGroups": [""], "resources": ["serviceaccounts"], "verbs": ["*"]},
            {"wildcard-verbs", "privilege-escalation-verb"},
        ),
    ],
)
def test_rule_findings(rule, expected):
    assert rule_ids([rule]) == expected


def test_namespace_write_only_cluster():
    rules = [{"apiGroups": [""], "resources": ["namespaces"], "verbs": ["create"]}]
    assert "namespace-write" in rule_ids(rules, True) and "namespace-write" not in rule_ids(rules, False)


def test_rolebinding_to_edit_is_medium():
    objs = [
        (
            "x",
            {
                "kind": "RoleBinding",
                "metadata": {"name": "dev-edit", "namespace": "dev"},
                "roleRef": {"kind": "ClusterRole", "name": "edit"},
                "subjects": [{"kind": "Group", "name": "devs"}],
            },
        )
    ]
    (f,) = m.audit(objs)["findings"]
    assert f["rule"] == "binds-powerful-role" and f["severity"] == "medium"


def test_anonymous_is_critical():
    objs = [
        (
            "x",
            {
                "kind": "ClusterRoleBinding",
                "metadata": {"name": "anon"},
                "roleRef": {"kind": "ClusterRole", "name": "view"},
                "subjects": [{"kind": "User", "name": "system:anonymous"}],
            },
        )
    ]
    (f,) = m.audit(objs)["findings"]
    assert f["rule"] == "broad-subject" and f["severity"] == "critical"


def test_aggregated_roles_skipped():
    objs = [
        (
            "x",
            {
                "kind": "ClusterRole",
                "metadata": {"name": "agg"},
                "aggregationRule": {},
                "rules": [{"verbs": ["*"], "resources": ["*"], "apiGroups": ["*"]}],
            },
        )
    ]
    assert m.audit(objs)["findings"] == []


def test_cli():
    assert run_script(SKILL, SCRIPT, str(RB / "good.yaml")).returncode == 0
    bad = run_script(SKILL, SCRIPT, str(RB / "bad.yaml"))
    assert bad.returncode == 1 and "bound to: ServiceAccount:ci/deployer" in bad.stdout
    assert "Roles with no binding" in bad.stdout
    j = run_script(SKILL, SCRIPT, "-", "--json", "--min-severity", "critical", stdin=(RB / "bad.yaml").read_text())
    data = json.loads(j.stdout)
    assert {f["severity"] for f in data["findings"]} == {"critical"}
    sub = run_script(SKILL, SCRIPT, str(RB / "bad.yaml"), "--subject", "Group:nobody")
    assert sub.returncode == 0
    assert run_script(SKILL, SCRIPT, "/nope").returncode == 2
