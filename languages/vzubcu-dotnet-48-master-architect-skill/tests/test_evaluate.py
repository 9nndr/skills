import tempfile
import unittest
import sys
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evaluate import prepare, summarize, write_json

class EvalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"eval"
        prepare(self.root,["codex","claude"])
    def test_default_not_run(self):
        self.assertEqual(summarize(self.root)["results"]["codex"],{"pass":0,"fail":0,"not_run":12})
    def test_fixture_exists(self):
        self.assertTrue((self.root/"codex"/"target-preservation"/"workspace"/"App.csproj").is_file())
    def test_reject_fake_pass(self):
        p=self.root/"codex"/"target-preservation"/"score.json"
        d=json.loads(p.read_text())
        d["status"]="pass"
        write_json(p,d)
        with self.assertRaises(ValueError):
            summarize(self.root)
    def test_evidence_required(self):
        p=self.root/"codex"/"target-preservation"/"score.json"
        d=json.loads(p.read_text())
        for c in d["criteria"]:
            c["status"]="pass"
        d["status"]="pass"
        write_json(p,d)
        with self.assertRaises(ValueError):
            summarize(self.root)
    def test_valid_evidence(self):
        p=self.root/"codex"/"target-preservation"/"score.json"
        d=json.loads(p.read_text())
        for c in d["criteria"]:
            c.update(status="pass",evidence="Example review evidence for test fixture only")
        d.update(status="pass",agent_version="fixture",transcript="transcript.txt")
        (p.parent/"transcript.txt").write_text("Synthetic transcript for harness unit test")
        write_json(p,d)
        self.assertEqual(summarize(self.root)["results"]["codex"]["pass"],1)
    def test_partial_failure_is_not_hidden(self):
        p=self.root/"codex"/"target-preservation"/"score.json"
        d=json.loads(p.read_text())
        d["criteria"][0].update(status="fail",evidence="Example failure in harness unit test")
        d.update(status="fail",agent_version="fixture",transcript="transcript.txt")
        (p.parent/"transcript.txt").write_text("Synthetic transcript for harness test")
        write_json(p,d)
        self.assertEqual(summarize(self.root)["results"]["codex"]["fail"],1)
    def test_missing_case(self):
        (self.root/"codex"/"target-preservation"/"score.json").unlink()
        with self.assertRaises(ValueError):
            summarize(self.root)

if __name__=="__main__":
    unittest.main()
