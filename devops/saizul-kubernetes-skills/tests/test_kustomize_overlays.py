import json
import shutil

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "kustomize-overlays", "kustomize_check.py"
m = load_script(SKILL, SCRIPT)
K = FIXTURES / "kustomize"


def check(root):
    files, findings, errors = m.check_tree(root)
    assert errors == []
    return files, findings


def pairs(findings):
    return {(f["rule"], f["file"]) for f in findings}


def test_good_tree_only_digest_hint():
    files, findings = check(K / "good")
    assert len(files) == 4
    assert pairs(findings) == {("prod-image-no-digest", "overlays/prod/kustomization.yaml")}


def test_bad_tree():
    files, findings = check(K / "bad")
    got = pairs(findings)
    base = "base/kustomization.yaml"
    prod = "overlays/prod/kustomization.yaml"
    dev = "overlays/dev/kustomization.yaml"
    for rule in (
        "duplicate-resource",
        "missing-resource",
        "file-outside-root",
        "dir-without-kustomization",
        "api-version-missing",
    ):
        assert (rule, base) in got, rule
    for rule in (
        "remote-unpinned",
        "missing-patch",
        "image-latest",
        "secret-literals",
        "name-suffix-hash-disabled",
        "overlay-no-namespace",
        "prod-image-no-digest",
    ):
        assert (rule, prod) in got, rule
    assert ("missing-patch", dev) in got and ("empty-patch", dev) in got and ("secret-file-in-tree", dev) in got
    deprecated = {f["message"] for f in findings if f["rule"] == "deprecated-field"}
    assert deprecated == {
        "commonLabels is deprecated",
        "vars is deprecated",
        "bases is deprecated",
        "patchesStrategicMerge is deprecated",
    }
    assert ("overlay-no-namespace", dev) not in got
    # pinned remote base is fine
    assert not any("ref=v1.2.0" in f["message"] for f in findings)


def test_secret_literal_values_not_shown():
    _files, findings = check(K / "bad")
    msg = next(f["message"] for f in findings if f["rule"] == "secret-literals")
    assert "username, password" in msg and "fake-not-real" not in msg


@pytest.mark.parametrize(
    "entry,pinned",
    [
        ("https://github.com/example/x//base?ref=v1.2.3", True),
        ("github.com/example/x//base?ref=0123abcd", True),
        ("git@github.com:example/x.git//base?ref=main", False),
        ("https://github.com/example/x//base", False),
    ],
)
def test_remote_pinning(tmp_path, entry, pinned):
    (tmp_path / "kustomization.yaml").write_text(
        f"apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n  - {entry}\n"
    )
    _files, findings = check(tmp_path)
    assert ("remote-unpinned" in {f["rule"] for f in findings}) is (not pinned)


def test_component_kind_and_yml_name(tmp_path):
    comp = tmp_path / "overlays" / "monitoring"
    comp.mkdir(parents=True)
    (comp / "kustomization.yml").write_text("apiVersion: kustomize.config.k8s.io/v1alpha1\nkind: Component\n")
    files, findings = check(tmp_path)
    assert len(files) == 1 and findings == []


def test_parse_error_reported(tmp_path):
    (tmp_path / "kustomization.yaml").write_text("resources: &r [a]\n")
    files, _findings, errors = m.check_tree(tmp_path)
    assert len(files) == 1 and errors and "anchors" in errors[0]


def test_scaffold_content():
    files = m.scaffold("web", "ghcr.io/example/web", ["dev", "prod"])
    assert set(files) == {
        "base/serviceaccount.yaml",
        "base/deployment.yaml",
        "base/service.yaml",
        "base/kustomization.yaml",
        "overlays/dev/kustomization.yaml",
        "overlays/dev/replicas.yaml",
        "overlays/prod/kustomization.yaml",
        "overlays/prod/replicas.yaml",
    }
    assert (
        "replicas: 3" in files["overlays/prod/replicas.yaml"] and "replicas: 1" in files["overlays/dev/replicas.yaml"]
    )
    assert "namespace: web-prod" in files["overlays/prod/kustomization.yaml"]
    for text in files.values():
        m.parse_yaml_documents(text)  # every generated file parses


def test_scaffold_output_passes_manifest_lint():
    lint = load_script("manifest-security-lint", "lint_manifests.py")
    objs, errors = lint.load_k8s_objects([str(K / "good" / "base")])
    assert errors == [] and lint.lint(objs) == []


def test_cli_check():
    assert run_script(SKILL, SCRIPT, "check", str(K / "good")).returncode == 0
    bad = run_script(SKILL, SCRIPT, "check", str(K / "bad"), "--json")
    assert bad.returncode == 1 and json.loads(bad.stdout)["kustomizations"] == 3
    assert run_script(SKILL, SCRIPT, "check", str(K / "good"), "--fail-on", "low").returncode == 1
    assert (
        run_script(
            SKILL, SCRIPT, "check", str(K / "good"), "--fail-on", "low", "--ignore", "prod-image-no-digest"
        ).returncode
        == 0
    )
    assert run_script(SKILL, SCRIPT, "check", str(K / "missing")).returncode == 2
    assert run_script(SKILL, SCRIPT, "check", str(K / "bad" / "empty-dir")).returncode == 2


def test_cli_scaffold(tmp_path):
    dry = run_script(
        SKILL, SCRIPT, "scaffold", "--app", "web", "--image", "ghcr.io/example/web", "--out", str(tmp_path)
    )
    assert dry.returncode == 0 and "dry run" in dry.stdout and not any(tmp_path.iterdir())
    w = run_script(
        SKILL,
        SCRIPT,
        "scaffold",
        "--app",
        "web",
        "--image",
        "ghcr.io/example/web",
        "--envs",
        "dev,prod",
        "--out",
        str(tmp_path),
        "--write",
    )
    assert w.returncode == 0 and (tmp_path / "overlays" / "prod" / "replicas.yaml").is_file()
    again = run_script(
        SKILL,
        SCRIPT,
        "scaffold",
        "--app",
        "web",
        "--image",
        "ghcr.io/example/web",
        "--envs",
        "dev,prod",
        "--out",
        str(tmp_path),
        "--write",
    )
    assert again.returncode == 1 and "would overwrite" in again.stderr
    forced = run_script(
        SKILL,
        SCRIPT,
        "scaffold",
        "--app",
        "web",
        "--image",
        "ghcr.io/example/web",
        "--envs",
        "dev,prod",
        "--out",
        str(tmp_path),
        "--write",
        "--force",
        "--json",
    )
    assert forced.returncode == 0 and json.loads(forced.stdout)["written"] is True
    assert run_script(SKILL, SCRIPT, "check", str(tmp_path)).returncode == 0
    shutil.rmtree(tmp_path / "base")
    assert run_script(SKILL, SCRIPT, "check", str(tmp_path)).returncode == 1  # overlays now point at a missing base


@pytest.mark.parametrize(
    "args",
    [
        ["--app", "Web", "--image", "ghcr.io/example/web"],
        ["--app", "web", "--image", "ghcr.io/example/web@sha256:abc"],
        ["--app", "web", "--image", "ghcr.io/example/web", "--envs", "dev,Prod"],
        ["--app", "web", "--image", "ghcr.io/example/web", "--tag", "bad tag"],
    ],
)
def test_cli_scaffold_rejects(args):
    assert run_script(SKILL, SCRIPT, "scaffold", *args).returncode == 2
