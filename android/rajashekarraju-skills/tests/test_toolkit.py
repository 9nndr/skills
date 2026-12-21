import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import toolkit as kit


class SkillHeader(unittest.TestCase):
    def test_author_indentation(self):
        header = (
            '---\nname: sample-skill\ndescription: "Example skill."\nlicense: Apache-2.0\n'
            'metadata:\n{indent}author: Raj\n---\n'
        )
        for indent, valid in (("  ", True), ("    ", True), ("", False), ("\t", False)):
            with self.subTest(indent=indent):
                match = kit.HEADER.fullmatch(header.format(indent=indent))
                self.assertEqual(bool(match), valid)


class Sandbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.home), CODEX_HOME=str(self.home / "codex"))
        self.base = self.home / ".agents/skills"
        self.names = kit.validate()
        self.name = "kotlin-concurrency"
        self.link = self.base / self.name

    def cli(self, *args, fail=False):
        p = subprocess.run([sys.executable, "-B", str(kit.ROOT / "scripts/toolkit.py"), *args],
                           cwd=self.home, env=self.env, capture_output=True, text=True)
        self.assertEqual(p.returncode, int(fail), p.stderr)
        return p.stderr if fail else p.stdout

    def test_preview_writes_nothing(self):
        self.assertIn("Would install", self.cli("install", "--instructions"))
        self.assertFalse(list(self.home.iterdir()))

    def test_selection_idempotence_and_real_references(self):
        self.cli("install", self.name, "--apply")
        self.assertEqual(list(self.base.iterdir()), [self.link])
        self.assertIn("No changes", self.cli("install", self.name, "--apply"))
        self.assertTrue((self.link / "../../guidelines/kotlin/concurrency.md").is_file())
        self.cli("uninstall", self.name)
        self.assertTrue(self.link.is_symlink())

    def test_conflict_aborts_entire_batch(self):
        self.link.mkdir(parents=True)
        self.assertIn("Conflicts", self.cli("install", "--apply", fail=True))
        self.assertEqual(list(self.base.iterdir()), [self.link])

    def test_instructions_opt_in_and_conflict(self):
        path = self.home / "codex/AGENTS.md"
        path.parent.mkdir()
        path.write_text("mine")
        self.cli("install", "--apply", "--instructions", fail=True)
        self.cli("install", "--apply")
        self.cli("uninstall", "--apply", "--instructions")
        self.assertEqual(path.read_text(), "mine")

    def test_preserve_foreign_broken_link(self):
        self.base.mkdir(parents=True)
        self.link.symlink_to(self.home / "missing")
        self.cli("install", "--apply", fail=True)
        self.cli("uninstall", "--apply")
        self.assertTrue(self.link.is_symlink())

    def test_round_trip(self):
        self.cli("install", "--apply", "--instructions")
        self.assertEqual(len(list(self.base.iterdir())), len(self.names))
        personal = self.base / "personal"
        personal.mkdir()
        self.cli("uninstall", "--apply", "--instructions")
        self.assertEqual(list(self.base.iterdir()), [personal])
        self.assertFalse((self.home / "codex/AGENTS.md").is_symlink())

    def test_unknown_path_rejected(self):
        self.cli("install", "../escape", "--apply", fail=True)
        self.assertFalse(self.base.exists())

    def test_late_failure_rolls_back(self):
        real = Path.symlink_to

        def fail_second(path, source):
            if path.name == self.names[1]:
                raise PermissionError("test")
            real(path, source)

        with patch.dict(os.environ, self.env), patch.object(Path, "symlink_to", fail_second):
            with self.assertRaises(PermissionError):
                kit.links("install", self.names, False, True)
        self.assertFalse(list(self.base.iterdir()))

    def test_export_all(self):
        for name in self.names:
            dest = self.home / name
            kit.export(name, dest)
            self.assertTrue((dest / "LICENSE").exists())
            self.assertIn("references/guidelines/", (dest / "SKILL.md").read_text())
            self.assertNotIn("../", (dest / "SKILL.md").read_text())
        self.cli("export", self.name, str(self.home / self.name), fail=True)

    def test_export_preserves_link_label(self):
        source = self.home / "source"
        shutil.copytree(kit.ROOT, source, ignore=shutil.ignore_patterns(".git", ".idea"))
        page = source / "skills" / self.name / "SKILL.md"
        reference = "../../guidelines/kotlin/concurrency.md"
        page.write_text(page.read_text() + f"\n[{reference}]({reference})\n")
        dest = self.home / self.name
        with patch.object(kit, "ROOT", source):
            kit.export(self.name, dest)
        exported = (dest / "SKILL.md").read_text()
        self.assertIn(f"[{reference}](references/guidelines/kotlin/concurrency.md)", exported)

    def broken(self, transform, message):
        copy = self.home / "copy"
        shutil.copytree(kit.ROOT, copy, ignore=shutil.ignore_patterns(".git"))
        page = copy / "skills" / self.name / "SKILL.md"
        page.write_text(transform(page.read_text()))
        with self.assertRaisesRegex(ValueError, message):
            kit.validate(copy)

    def test_wrong_name(self):
        self.broken(lambda s: s.replace(self.name, "different"), "name mismatch")

    def test_missing_reference(self):
        self.broken(lambda s: s.replace("concurrency.md", "absent.md"), "missing or external")

    def test_cycle(self):
        copy = self.home / "copy"
        shutil.copytree(kit.ROOT, copy, ignore=shutil.ignore_patterns(".git"))
        (copy / "workflows/delivery.md").write_text("[self](delivery.md)")
        with self.assertRaisesRegex(ValueError, "cycle"):
            kit.validate(copy)

    def test_escaped_reference(self):
        self.broken(lambda s: s + "[escape](../../../private.md)", "missing or external")

    def test_invalid_metadata(self):
        self.broken(lambda s: s.replace("description:", "description"), "header")

    def test_removed_skill_can_be_uninstalled(self):
        self.base.mkdir(parents=True)
        stale = self.base / "retired-skill"
        stale.symlink_to(kit.ROOT / "skills" / stale.name)
        self.cli("uninstall", "--apply")
        self.assertFalse(stale.is_symlink())

    def test_uninstall_rejects_traversal(self):
        self.cli("uninstall", "../outside", "--apply", fail=True)
