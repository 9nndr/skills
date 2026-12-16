"""The embedded mini YAML parser: identical in every script, correct on manifest YAML."""

import json
import re

import pytest

from conftest import SKILLS, load_script

PAT = re.compile(r"# --- begin mini-yaml.*?# --- end mini-yaml ---", re.S)
SCRIPTS = sorted(p for p in SKILLS.glob("*/scripts/*.py") if PAT.search(p.read_text(encoding="utf-8")))

m = load_script("manifest-security-lint", "lint_manifests.py")


def test_block_is_identical_everywhere():
    assert len(SCRIPTS) >= 7
    blocks = {PAT.search(p.read_text(encoding="utf-8")).group(0) for p in SCRIPTS}
    assert len(blocks) == 1, "edit the mini-yaml block in one script and copy it to all others"


MANIFEST = """# leading comment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web   # trailing comment
  labels: {app: web, tier: "front end"}
  annotations:
    note: "a: b # not a comment"
    single: 'it''s'
spec:
  replicas: 3
  paused: false
  ratio: 0.5
  nothing: null
  tilde: ~
  template:
    spec:
      containers:
      - name: app
        image: nginx:1.27
        args: ["--port", "8080", 'x y']
        ports:
          - containerPort: 80
            protocol: TCP
      - name: side
        command:
          - sh
          - -c
          - |
            echo one
            echo two
---
apiVersion: v1
kind: ConfigMap
data:
  script.sh: |
    #!/bin/sh
    echo "x"

  folded: >-
    a
    b
  keep: |+
    line

  empty:
  nested:
  - - a
    - b
  - c
  url: http://example.com:8080/path
...
"""


def test_parses_manifest():
    docs = m.parse_yaml_documents(MANIFEST)
    assert len(docs) == 2
    dep, cm = docs
    assert dep["metadata"]["name"] == "web"
    assert dep["metadata"]["labels"] == {"app": "web", "tier": "front end"}
    assert dep["metadata"]["annotations"] == {"note": "a: b # not a comment", "single": "it's"}
    assert dep["spec"]["replicas"] == 3 and dep["spec"]["paused"] is False
    assert dep["spec"]["ratio"] == 0.5 and dep["spec"]["nothing"] is None and dep["spec"]["tilde"] is None
    c0, c1 = dep["spec"]["template"]["spec"]["containers"]
    assert c0["args"] == ["--port", "8080", "x y"]
    assert c0["ports"] == [{"containerPort": 80, "protocol": "TCP"}]
    assert c1["command"] == ["sh", "-c", "echo one\necho two\n"]
    assert cm["data"]["script.sh"] == '#!/bin/sh\necho "x"\n'
    assert cm["data"]["folded"] == "a b"
    assert cm["data"]["keep"].startswith("line\n")
    assert cm["data"]["empty"] is None
    assert cm["data"]["nested"] == [["a", "b"], "c"]
    assert cm["data"]["url"] == "http://example.com:8080/path"


def test_scalars():
    s = m._scalar
    assert s("1.10") == 1.1 and s('"1.10"') == "1.10" and s("0.3.1") == "0.3.1"
    assert s("-5") == -5 and s("1e3") == 1000.0 and s("TRUE") is True
    assert s("v1") == "v1" and s("100m") == "100m" and s("[]") == [] and s("{}") == {}
    assert s('"tab\\there"') == "tab\there"


def test_json_input_and_lists():
    text = json.dumps({"kind": "List", "items": [{"kind": "Pod"}, {"kind": "Service"}]})
    docs = m.parse_yaml_documents(text)
    assert [o["kind"] for o in m.iter_k8s_objects(docs[0])] == ["Pod", "Service"]
    assert list(m.iter_k8s_objects({"kind": "PodList", "items": [{"kind": "Pod"}]})) == [{"kind": "Pod"}]
    assert list(m.iter_k8s_objects({})) == []


def test_empty_documents_dropped():
    assert m.parse_yaml_documents("---\n# only a comment\n---\na: 1\n---\n") == [{"a": 1}]
    assert m.parse_yaml_documents("") == []


@pytest.mark.parametrize(
    "text,msg",
    [
        ("a: &anchor 1\n", "anchors"),
        ("a: *ref\n", "anchors"),
        ("a:\n\tb: 1\n", "tab"),
        ("a: 1\n  b: 2\n", "indentation"),
        ("<<: {a: 1}\n", "merge keys"),
        ("- a\nb: 1\n", "unexpected"),
    ],
)
def test_errors(text, msg):
    with pytest.raises(m.YamlError, match=msg):
        m.parse_yaml_documents(text)


def test_error_line_numbers():
    with pytest.raises(m.YamlError, match="line 5"):
        m.parse_yaml_documents("a: 1\n---\nb: 2\nc:\n  d: *x\n")


def test_load_k8s_objects(tmp_path):
    (tmp_path / "a.yaml").write_text("kind: A\n---\nkind: B\n")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "c.json").write_text('{"kind": "C"}')
    (tmp_path / "bad.yml").write_text("x: &y 1\n")
    (tmp_path / "notes.txt").write_text("kind: Ignored\n")
    objs, errors = m.load_k8s_objects([str(tmp_path), str(tmp_path / "missing.yaml")])
    assert sorted(o["kind"] for _s, o in objs) == ["A", "B", "C"]
    assert len(errors) == 2 and any("missing.yaml" in e for e in errors)


def test_load_stdin():
    import io

    objs, errors = m.load_k8s_objects(["-"], stdin=io.StringIO("kind: Pod\n"))
    assert errors == [] and objs == [("<stdin>", {"kind": "Pod"})]
