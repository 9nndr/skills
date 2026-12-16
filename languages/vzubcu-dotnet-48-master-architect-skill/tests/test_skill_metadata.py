import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_skill import validate_frontmatter
from sync_bundles import NAME,CANONICAL

class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.skill=(CANONICAL/"SKILL.md").read_text(encoding="utf-8")
    def test_valid(self):
        self.assertEqual(validate_frontmatter(self.skill,NAME)["license"],"MIT")
    def test_wrong_name(self):
        with self.assertRaises(ValueError):
            validate_frontmatter(self.skill,"other")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate_frontmatter(self.skill.replace("license: MIT","license: MIT\nlicense: MIT"),NAME)
    def test_unknown_field(self):
        with self.assertRaises(ValueError):
            validate_frontmatter(self.skill.replace("license: MIT","version: 2.2.0"),NAME)
    def test_description_limit(self):
        import re
        with self.assertRaises(ValueError):
            validate_frontmatter(re.sub(r"^description: .+$","description: "+"x"*1025,self.skill,flags=re.M),NAME)

if __name__=="__main__":
    unittest.main()
