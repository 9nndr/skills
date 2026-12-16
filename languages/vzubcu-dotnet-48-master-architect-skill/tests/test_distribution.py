import tempfile
import unittest
import sys
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_skill import validate
from package_skill import package
from sync_bundles import NAME

class DistributionTests(unittest.TestCase):
    def test_validate(self):
        files,refs=validate()
        self.assertEqual(refs,15)
        self.assertEqual(files,17)
    def test_reproducible_zip(self):
        with tempfile.TemporaryDirectory() as d:
            a,ha=package(Path(d)/"one")
            b,hb=package(Path(d)/"two")
            self.assertEqual(ha,hb)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with zipfile.ZipFile(a) as z:
                names=z.namelist()
                self.assertEqual(len(names),19)
                self.assertIn(NAME+"/SKILL.md",names)
                self.assertIn(NAME+"/scripts/inspect_framework.py",names)
                self.assertIn(NAME+"/VERSION",names)
                self.assertTrue(all(n.startswith(NAME+"/") and ".." not in n.split("/") for n in names))
            self.assertTrue(a.with_suffix(".zip.sha256").read_text().startswith(ha+"  "))
if __name__=="__main__":
    unittest.main()
