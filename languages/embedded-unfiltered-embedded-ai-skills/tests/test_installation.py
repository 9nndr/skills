from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from deploy import Installation, atomic_json, drift, operate, rename_exclusive
from library import ROOT as LIBRARY_ROOT, load_release
import platform_fs


class InstallationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="engineering-skills-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "test home \u2603"
        self.home.mkdir()
        self.codex = self.root / "codex profile"
        self.env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home),
                    "CODEX_HOME": str(self.codex), "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        self.skills = self.home / ".agents" / "skills"
        self.ledger = self.skills.parent / ".codex-engineering-skills" / "manifest.json"
        self.name = "embedded-review"

    def cli(self, cmd, *options, root=ROOT, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", root / "scripts/deploy.py", "list" if cmd == "list-skills" else cmd, *options],
            cwd=self.root, env=self.env, capture_output=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def install(self):
        return self.cli("install", "--skill", self.name)

    def directory_link(self, link, target):
        if os.name == "nt":
            from _winapi import CreateJunction
            CreateJunction(str(target), str(link))
        else:
            link.symlink_to(target, target_is_directory=True)

    def test_all_profiles(self):
        for profile, skills in load_release()[0]["profiles"].items():
            with self.subTest(profile=profile):
                project = self.root / profile
                project.mkdir()
                self.cli("install", "--profile", profile, "--project", project)
                self.assertEqual({path.name for path in (project / ".agents/skills").iterdir()}, set(skills))
        self.assertFalse(self.skills.exists())

    def test_project_lifecycle_has_independent_ownership(self):
        scope = ("--project", self.root)
        self.cli("install", *scope, "--skill", self.name, "--dry-run")
        self.assertFalse((self.root / ".agents").exists())
        self.cli("install", *scope, "--skill", self.name)
        self.install()
        self.cli("update", *scope, root=self.changed_checkout())
        self.cli("uninstall", *scope, "--yes")
        self.assertTrue((self.skills / self.name / "SKILL.md").is_file())
        self.assertFalse((self.root / ".agents/skills" / self.name).exists())

    def changed_checkout(self):
        checkout = self.root / "changed checkout"
        for directory in ("scripts", "skills", "config"):
            shutil.copytree(ROOT / directory, checkout / directory, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(ROOT / "manifest.json", checkout / "manifest.json")
        release = json.loads((checkout / "manifest.json").read_text())
        release["version"] = "1.2.1"
        (checkout / "manifest.json").write_text(json.dumps(release), encoding="utf-8")
        entry = checkout / "skills" / self.name / "SKILL.md"
        entry.write_text(entry.read_text(encoding="utf-8") + "\nRecord the exact build ID.\n", encoding="utf-8")
        return checkout

    def test_preview_profile_plus_skill_is_read_only(self):
        output = self.cli("install", "--profile", "core", "--skill", "engineering-calculators",
                          "--global-agents", "--dry-run")
        self.assertIn("planned installed embedded-review", output)
        self.assertIn("planned installed engineering-calculators", output)
        self.assertFalse((self.home / ".agents").exists())
        self.assertFalse(self.codex.exists())

    def test_help_and_selection_errors(self):
        self.assertIn("--profile", self.cli("install", "--help"))
        self.cli("install", "--skill", "../escape", expected=1)
        self.cli("install", "--profile", "missing-profile", expected=1)
        self.cli("install", "--replace-global-agents", expected=2)
        self.cli("uninstall", expected=2)
        self.assertFalse(self.skills.exists())

    def test_case_variant_of_unmanaged_package_is_preserved(self):
        target = self.skills / self.name.upper()
        target.mkdir(parents=True)
        (target / "notes.txt").write_text("keep")
        self.assertIn("case-insensitive path collision", self.cli("install", "--skill", self.name, expected=1))
        self.assertEqual((target / "notes.txt").read_text(), "keep")

    def test_nonportable_ownership_paths_are_rejected(self):
        self.install()
        data = json.loads(self.ledger.read_text(encoding="utf-8"))
        for name in ("AUX.txt", "scripts/COM1.py", "skill.md", "other."):
            with self.subTest(name=name):
                data["skills"][self.name]["files"][name] = "a" * 64
                self.ledger.write_text(json.dumps(data), encoding="utf-8")
                self.cli("uninstall", "--yes", expected=1)
                self.assertTrue((self.skills / self.name / "SKILL.md").is_file())
                del data["skills"][self.name]["files"][name]

    def test_complete_install_is_idempotent_and_uses_installed_copies(self):
        self.cli("install", "--profile", "complete")
        baseline = self.ledger.read_bytes()
        baseline_inode = self.ledger.stat().st_ino
        self.assertEqual(len(list(self.skills.iterdir())), len(load_release()[0]["skills"]))
        self.assertFalse((self.skills / self.name).is_symlink())
        calculator = self.skills / "engineering-calculators" / "scripts" / "calculate.py"
        result = subprocess.run(
            [sys.executable, str(calculator), "adc", "--bits", "12", "--reference-v", "3.3", "--input-v", "3.3"],
            cwd=self.root, env=self.env, capture_output=True, text=True, check=True, timeout=10,
        )
        self.assertEqual(json.loads(result.stdout)["code"], 4095)
        self.cli("install")
        self.assertEqual(self.ledger.read_bytes(), baseline)
        self.assertEqual(self.ledger.stat().st_ino, baseline_inode)
        self.assertFalse(self.codex.exists())

    def test_unmanaged_collision_and_symlink_sources_are_preserved(self):
        destination = self.skills / self.name
        destination.mkdir(parents=True)
        (destination / "user").write_text("original")
        self.assertIn("unmanaged destination", self.cli("install", "--skill", self.name, expected=1))
        self.assertEqual((destination / "user").read_text(), "original")
        link = self.skills / "embedded-c-cpp"
        self.directory_link(link, destination)
        self.cli("install", "--skill", "embedded-c-cpp", expected=1)
        self.assertTrue(link.is_dir())

    def test_redirected_root_is_rejected(self):
        external = self.root / "outside"
        external.mkdir()
        self.directory_link(self.home / ".agents", external)
        self.cli("install", "--skill", self.name, expected=1)
        self.assertEqual(list(external.iterdir()), [])

    def test_symlinked_global_target_is_rejected(self):
        external = self.root / "outside"
        external.mkdir()
        self.codex.mkdir()
        target = external / "instructions"
        target.write_text("keep")
        try:
            (self.codex / "AGENTS.md").symlink_to(target)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Creating file symlinks requires Windows privileges")
            raise
        self.cli("install", "--skill", self.name, "--global-agents", "--replace-global-agents", expected=1)
        self.assertEqual(target.read_text(), "keep")

    def test_plugin_cache_is_not_a_profile_directory(self):
        cache = self.codex / "plugins" / "cache" / "plugin"
        cache.mkdir(parents=True)
        self.env["CODEX_HOME"] = str(cache)
        self.cli("install", "--skill", self.name, "--global-agents", expected=1)
        self.assertEqual(list(cache.iterdir()), [])

    def test_parallel_deployment_is_excluded(self):
        self.install()
        with patch.dict(os.environ, self.env), Installation().locked(False):
            self.cli("uninstall", "--yes", expected=1)
            self.cli("list-skills", expected=1)
            self.assertTrue((self.skills / self.name / "SKILL.md").is_file())
        with patch.dict(os.environ, self.env), Installation().locked(True):
            self.cli("list-skills")
            self.cli("uninstall", "--yes", expected=1)

    def test_missing_validation_dependency_is_actionable(self):
        result = subprocess.run(
            [sys.executable, "-S", ROOT / "scripts/deploy.py", "validate"],
            cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Install requirements.txt", result.stderr)

    def test_platform_wrappers(self):
        if os.name == "nt":
            shell = shutil.which("pwsh") or shutil.which("powershell")
            extension = ".ps1"
            prefix = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
        else:
            shell = shutil.which("bash")
            extension = ".sh"
            prefix = [shell]
        if not shell:
            self.skipTest("Platform wrapper shell is unavailable")
        env = {**self.env, "PATH": str(Path(sys.executable).parent) + os.pathsep + self.env["PATH"]}
        project = self.root / "wrapper project \u2603"
        project.mkdir()
        scope = ["--project", str(project) + (os.sep if os.name == "nt" else "")]
        for command, options in (
            ("validate", []), ("install", [*scope, "--skill", self.name]), ("list-skills", scope),
            ("update", [*scope, "--dry-run"]), ("recover", scope), ("uninstall", [*scope, "--yes"]),
        ):
            result = subprocess.run(
                [*prefix, ROOT / "scripts" / (command + extension), *options],
                cwd=self.root, env=env, capture_output=True, encoding="utf-8", timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((project / ".agents/skills" / self.name).exists())
        if os.name == "nt":
            result = subprocess.run(
                [*prefix, ROOT / "scripts/validate.ps1"], cwd=self.root,
                env={**env, "PATH": ""}, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Python 3.11+ is required", result.stderr)

    def test_powershell_exact_argument_transport(self):
        if os.name != "nt":
            return
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        shells = [str(shell)]
        if pwsh := shutil.which("pwsh"):
            shells.append(pwsh)
        for name in ("deploy", "install", "update", "uninstall", "list-skills", "validate", "recover"):
            shutil.copyfile(ROOT / f"scripts/{name}.ps1", self.root / f"{name}.ps1")
        (self.root / "deploy.py").write_text(
            "import json, sys; print(json.dumps(sys.argv[1:])); sys.exit(23)", encoding="utf-8")
        expected = ["--project", str(self.root / ("path \u2603 " + "x" * 220)) + "\\",
                    "--empty", "", "--literal", 'a"b\\\" c', "--next", "last"]
        env = {**self.env, "PATH": str(Path(sys.executable).parent) + os.pathsep + self.env["PATH"],
               "WRAPPER_ARGS": json.dumps(expected)}
        # Construct args inside PowerShell so Python's own process launcher
        # does not introduce a separate native quoting boundary into this test.
        expression = "$tokens = ConvertFrom-Json $env:WRAPPER_ARGS; & $env:WRAPPER_PATH @tokens; exit $LASTEXITCODE"
        for shell in shells:
            for wrapper, command in (("install", "install"), ("update", "update"),
                                     ("uninstall", "uninstall"), ("list-skills", "list"),
                                     ("validate", "validate"), ("recover", "recover")):
                with self.subTest(shell=shell, wrapper=wrapper):
                    result = subprocess.run(
                        [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", expression],
                        env={**env, "WRAPPER_PATH": str(self.root / f"{wrapper}.ps1")},
                        capture_output=True, encoding="utf-8", timeout=20,
                    )
                    self.assertEqual(result.returncode, 23, result.stderr)
                    self.assertEqual(json.loads(result.stdout), [command, *expected])
            syntax = subprocess.run(
                [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ROOT / "scripts/uninstall.ps1"],
                env=env, cwd=self.root, capture_output=True, text=True, timeout=20,
            )
            self.assertEqual(syntax.returncode, 2, syntax.stderr)

    @unittest.skipUnless(os.name == "nt", "requires Windows path semantics")
    def test_windows_long_project_path(self):
        project = self.root
        while len(str(project)) < 285:
            project = project / ("deep " + "x" * 27)
        # Explicit namespace syntax is rejected even if the host supports it.
        self.assertIn("Unsafe local project root",
                      self.cli("list-skills", "--project", "\\\\?\\" + str(project), expected=1))
        try:
            project.mkdir(parents=True)
        except OSError as exc:
            if getattr(exc, "winerror", None) != 206:
                raise
            self.skipTest("Host has not enabled ordinary Win32 long paths")
        self.cli("install", "--project", project, "--skill", self.name)
        self.assertTrue((project / ".agents/skills" / self.name / "SKILL.md").is_file())
        self.cli("uninstall", "--project", project, "--yes")

    def test_parent_substitution_cannot_redirect_move(self):
        for replace_source in (False, True):
            with self.subTest(replace_source=replace_source):
                base = self.root / str(replace_source)
                source, destination, outside, detached = [base / name for name in ("src", "dst", "out", "held")]
                for path in (source, destination, outside):
                    path.mkdir(parents=True)
                (source / "skill").mkdir()
                if replace_source:
                    (outside / "skill").mkdir()
                changed = source if replace_source else destination
                if os.name == "nt":
                    native = platform_fs.windows_move

                    def race(*args):
                        with self.assertRaises(OSError):
                            changed.rename(detached)
                        native(*args)

                    method = "windows_move"
                else:
                    native = platform_fs.posix_move

                    def race(*args):
                        changed.rename(detached)
                        self.directory_link(changed, outside)
                        native(*args)

                    method = "posix_move"
                with patch.object(platform_fs, method, side_effect=race):
                    rename_exclusive(source / "skill", destination / "skill")
                self.assertEqual((outside / "skill").exists(), replace_source)
                expected = detached if os.name != "nt" and not replace_source else destination
                self.assertTrue((expected / "skill").is_dir())

    def test_postpublication_commit_failure_leaves_target_and_journal(self):
        release, source = load_release()
        old = {"version": release["version"], "files": source[self.name]}
        changed = self.changed_checkout()
        newer, files = load_release(changed)
        new = {"version": newer["version"], "files": files[self.name]}
        for scenario in ("clean", "edited", "identical replacement", "unmanaged replacement"):
            with self.subTest(scenario=scenario):
                project = self.root / scenario
                project.mkdir()
                installation = Installation(str(project))
                target = installation.skills / self.name
                with installation.locked(False):
                    data = installation.load()
                    installation.change(data, self.name, None, old)

                    def fail_commit(*args):
                        if "replacement" in scenario:
                            saved = target.with_name("saved")
                            target.rename(saved)
                            if scenario == "identical replacement":
                                shutil.copytree(saved, target)
                            else:
                                target.mkdir()
                                (target / "user.txt").write_text("keep me")
                        elif scenario == "edited":
                            (target / "user.txt").write_text("keep me")
                        raise OSError("injected manifest failure")

                    with patch("deploy.ROOT", changed), patch.object(installation, "save_record", fail_commit):
                        with self.assertRaisesRegex(ValueError, "publication retained"):
                            installation.change(data, self.name, old, new)
                    tx, = installation.state.glob("transaction-*")
                    self.assertTrue((tx / "operation.json").is_file())
                    self.assertTrue((tx / "previous/SKILL.md").is_file())
                    self.assertTrue(target.is_dir())
                    if scenario == "clean":
                        installation.recover(data, True)
                        self.assertEqual((target / "SKILL.md").read_bytes(),
                                         (ROOT / "skills" / self.name / "SKILL.md").read_bytes())
                    else:
                        with self.assertRaises(ValueError):
                            installation.recover(data, True)
                        if scenario != "identical replacement":
                            self.assertEqual((target / "user.txt").read_text(), "keep me")

    def test_committed_cleanup_failure_keeps_journal_and_extras(self):
        release, source = load_release()
        new = {"version": release["version"], "files": source[self.name]}
        with patch.dict(os.environ, self.env):
            installation = Installation()
        with installation.locked(False):
            data = installation.load()
            save = installation.save_record

            def add_extra(*args):
                save(*args)
                tx, = installation.state.glob("transaction-*")
                (tx / "unexpected.txt").write_text("keep")

            def block_rename(source, destination):
                if destination.name.startswith(("completed-", "recovered-")):
                    raise PermissionError("injected archive failure")
                rename_exclusive(source, destination)

            with patch.object(installation, "save_record", add_extra):
                with patch("deploy.rename_exclusive", side_effect=block_rename):
                    with self.assertRaisesRegex(PermissionError, "injected archive failure"):
                        installation.change(data, self.name, None, new)
            tx, = installation.state.glob("transaction-*")
            self.assertTrue((tx / "operation.json").is_file())
            records = installation.load(allow_interrupted=True)
            with patch("deploy.rename_exclusive", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    installation.recover(records, True)
            installation.recover(records, True)
            installation.recover(records, True)
            archive, = installation.state.glob("recovered-*")
            self.assertEqual((archive / "unexpected.txt").read_text(), "keep")
            self.assertTrue((archive / "operation.json").is_file())
            self.assertEqual(installation.load()["skills"][self.name], new)

    def test_recovery_rejects_replacement_between_plan_and_move(self):
        tx = self.interrupt_at_commit("install")
        target = self.skills / self.name
        with patch.dict(os.environ, self.env):
            installation = Installation()

        def swap(source, destination, **options):
            if source == target:
                held = target.with_name("held")
                target.rename(held)
                shutil.copytree(held, target)
            rename_exclusive(source, destination, **options)

        with installation.locked(False), patch("deploy.rename_exclusive", side_effect=swap):
            data = installation.load(allow_interrupted=True)
            with self.assertRaisesRegex(ValueError, "Recovery source changed"):
                installation.recover(data, True)
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertTrue((tx / "operation.json").is_file())
        self.assertFalse((tx / "displaced").exists())

    def test_detachment_refuses_late_live_replacement(self):
        release, inventory = load_release()
        original = {"version": release["version"], "files": inventory[self.name]}
        for operation in ("update", "uninstall"):
            for scenario in ("replacement", "identical", "in-place edit"):
                with self.subTest(operation=operation, scenario=scenario):
                    project = self.root / f"{operation}-{scenario}"
                    project.mkdir()
                    installation = Installation(str(project))
                    target = installation.skills / self.name
                    held = target.with_name("original-held")
                    replacement = {**original, "version": "9.9.9"} if operation == "update" else None
                    with installation.locked(False):
                        data = installation.load()
                        installation.change(data, self.name, None, original)
                        before = installation.ledger.read_bytes()

                        def substitute(source, destination, **kwargs):
                            if source == target:
                                if scenario != "in-place edit":
                                    target.rename(held)
                                if scenario == "identical":
                                    shutil.copytree(held, target)
                                else:
                                    target.mkdir(exist_ok=True)
                                    (target / "mine.txt").write_text("keep at live path", encoding="utf-8")
                            rename_exclusive(source, destination, **kwargs)

                        with patch("deploy.rename_exclusive", side_effect=substitute):
                            with self.assertRaisesRegex(ValueError, "Managed directory changed before detachment"):
                                installation.change(data, self.name, original, replacement)
                        self.assertTrue(target.is_dir())
                        if scenario != "in-place edit":
                            self.assertTrue((held / "SKILL.md").is_file())
                        if scenario == "identical":
                            self.assertEqual((target / "SKILL.md").read_bytes(), (held / "SKILL.md").read_bytes())
                        else:
                            self.assertEqual((target / "mine.txt").read_text(), "keep at live path")
                        self.assertEqual(installation.ledger.read_bytes(), before)
                        self.assertEqual(installation.load()["skills"][self.name], original)
                        self.assertFalse(list(installation.state.glob("recovered-*/previous")))

    def test_cli_operation_anchors_identity_before_inventory_check(self):
        self.install()
        with patch.dict(os.environ, self.env):
            installation = Installation()
        target = self.skills / self.name
        held = target.with_name("original-held")
        args = type("Args", (), {"command": "uninstall", "dry_run": False, "skill": [self.name]})
        release, source = load_release()

        def inspect_then_substitute(path, record):
            result = drift(path, record)
            if path == target and not held.exists():
                target.rename(held)
                shutil.copytree(held, target)
            return result

        with installation.locked(False), patch("deploy.drift", side_effect=inspect_then_substitute):
            before = self.ledger.read_bytes()
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as error:
                self.assertFalse(operate(installation, installation.load(), release, source, args))
            self.assertIn("Managed directory changed before detachment", error.getvalue())
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertTrue((held / "SKILL.md").is_file())
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_initialization_fault_boundaries_leave_recoverable_state(self):
        release, inventory = load_release()
        record = {"version": release["version"], "files": inventory[self.name]}
        for boundary in ("before journal", "during journal", "invalid journal", "before activation", "after activation"):
            with self.subTest(boundary=boundary):
                project = self.root / boundary
                project.mkdir()
                installation = Installation(str(project))
                target = installation.skills / self.name
                with installation.locked(False):
                    data = installation.load()
                    installation.change(data, self.name, None, record)
                    original = (target / "SKILL.md").read_bytes()

                    def write(path, payload):
                        if boundary == "before journal":
                            raise KeyboardInterrupt
                        if boundary == "during journal":
                            path.with_name(".manifest-partial").write_text("{", encoding="utf-8")
                            raise KeyboardInterrupt
                        if boundary == "invalid journal":
                            atomic_json(path, {**payload, "original_id": [0, 0]})
                            return
                        atomic_json(path, payload)

                    def activate(source, destination, **kwargs):
                        if destination.name.startswith("transaction-") and boundary == "before activation":
                            raise KeyboardInterrupt
                        rename_exclusive(source, destination, **kwargs)
                        if destination.name.startswith("transaction-") and boundary == "after activation":
                            raise KeyboardInterrupt

                    error = ValueError if boundary == "invalid journal" else KeyboardInterrupt
                    with patch("deploy.atomic_json", side_effect=write), patch("deploy.rename_exclusive", side_effect=activate):
                        with self.assertRaises(error):
                            installation.change(data, self.name, record, None)
                    self.assertEqual((target / "SKILL.md").read_bytes(), original)
                    if boundary == "after activation":
                        tx, = installation.state.glob("transaction-*")
                        self.assertTrue((tx / "operation.json").is_file())
                        installation.recover(installation.load(allow_interrupted=True), True)
                        installation.recover(installation.load(), True)
                    else:
                        self.assertFalse(list(installation.state.glob("transaction-*")))
                        self.assertTrue(list(installation.state.glob("staging-*")))
                    self.assertEqual(installation.load()["skills"][self.name], record)
                    installation.change(data, self.name, record, None)
                    self.assertFalse(target.exists())

    def test_recovery_refuses_substituted_and_unidentified_backups(self):
        for scenario in ("substituted", "legacy"):
            with self.subTest(scenario=scenario):
                self.install()
                tx = self.interrupt_at_commit("uninstall")
                previous = tx / "previous"
                held = tx / "original-held"
                if scenario == "substituted":
                    previous.rename(held)
                    shutil.copytree(held, previous)
                    expected = "Original backup was replaced"
                else:
                    journal = tx / "operation.json"
                    operation = json.loads(journal.read_text(encoding="utf-8"))
                    del operation["original_id"]
                    atomic_json(journal, operation)
                    expected = "Journal has no original directory identity"
                self.assertIn(expected, self.cli("recover", "--apply", expected=1))
                self.assertFalse((self.skills / self.name).exists())
                self.assertTrue((previous / "SKILL.md").is_file())
                self.assertIn(self.name, json.loads(self.ledger.read_text())["skills"])
                if scenario == "substituted":
                    self.assertTrue((held / "SKILL.md").is_file())
                    previous.rename(tx / "substitute-held")
                    held.rename(previous)
                    self.cli("recover", "--apply")
                    self.assertTrue((self.skills / self.name / "SKILL.md").is_file())

    def test_global_instructions_opt_in_and_backup(self):
        self.codex.mkdir()
        original = self.codex / "AGENTS.md"
        original.write_text("private custom instructions")
        override = self.codex / "AGENTS.override.md"
        override.write_text("override")
        self.install()
        self.cli("install", "--skill", self.name, "--global-agents", expected=1)
        self.assertEqual(original.read_text(), "private custom instructions")
        self.cli("install", "--skill", self.name, "--global-agents",
                 "--replace-global-agents", "--dry-run")
        self.assertEqual(len(list(self.codex.iterdir())), 2)
        output = self.cli("install", "--skill", self.name, "--global-agents", "--replace-global-agents")
        self.assertIn("AGENTS.override.md", output)
        self.assertEqual(original.read_bytes(), (ROOT / "config" / "AGENTS.md").read_bytes())
        backup, = self.codex.glob("AGENTS.md.backup-*")
        self.assertEqual(backup.read_text(), "private custom instructions")
        self.cli("install", "--skill", self.name, "--global-agents", "--replace-global-agents")
        self.assertEqual(len(list(self.codex.glob("AGENTS.md.backup-*"))), 1)
        self.cli("uninstall", "--yes")
        self.assertTrue(original.exists())
        self.assertEqual(override.read_text(), "override")

    def test_clean_update_and_drift(self):
        self.install()
        source = self.changed_checkout()
        dest = self.skills / self.name / "SKILL.md"
        old = dest.read_text()
        self.assertIn("planned updated", self.cli("update", "--dry-run", root=source))
        self.assertEqual(dest.read_text(), old)
        self.assertIn("update available", self.cli("list-skills", root=source))
        self.cli("update", root=source)
        self.assertIn("Record the exact build ID", dest.read_text())
        self.assertIn("managed 1.2.1", self.cli("list-skills", root=source))
        extra = dest.parent / "my-notes.txt"
        extra.write_text("keep")
        self.assertIn("unmanaged my-notes.txt", self.cli("update", root=source, expected=1))
        self.cli("uninstall", "--yes", root=source, expected=1)
        self.assertEqual(extra.read_text(), "keep")
        extra.unlink()
        dest.write_text("local edits")
        self.assertIn("modified SKILL.md", self.cli("uninstall", "--yes", root=source, expected=1))
        self.assertEqual(dest.read_text(), "local edits")
        dest.unlink()
        self.assertIn("missing SKILL.md", self.cli("list-skills", root=source))

    def test_safe_uninstall_keeps_unrelated_skill(self):
        self.install()
        unrelated = self.skills / "private-skill"
        unrelated.mkdir()
        (unrelated / "SKILL.md").write_text("private")
        self.cli("uninstall", "--dry-run")
        self.assertTrue((self.skills / self.name).is_dir())
        self.cli("uninstall", "--yes")
        self.cli("uninstall", "--yes")
        self.assertFalse((self.skills / self.name).exists())
        self.assertEqual((unrelated / "SKILL.md").read_text(), "private")
        self.assertEqual(json.loads(self.ledger.read_text())["skills"], {})

    def test_tampered_manifest_cannot_authorize_traversal(self):
        self.install()
        data = json.loads(self.ledger.read_text())
        records = data["skills"]
        records[self.name]["files"]["../../important"] = "a" * 64
        self.ledger.write_text(json.dumps(data))
        self.cli("uninstall", "--yes", expected=1)
        self.assertTrue((self.skills / self.name / "SKILL.md").is_file())

    def test_interrupted_transaction_blocks_mutation(self):
        self.install()
        (self.ledger.parent / "transaction-interrupted").mkdir()
        self.assertIn("Interrupted deployment", self.cli("uninstall", "--yes", expected=1))
        self.assertTrue((self.skills / self.name / "SKILL.md").is_file())

    def interrupt_at_commit(self, command, *, committed=False, root=ROOT):
        crash = """
import os
import signal
import sys
from unittest.mock import patch
sys.path.insert(0, sys.argv.pop(1))
from deploy import Installation, main
after = sys.argv.pop(1) == "after"
original = Installation.save_record

def interrupted(self, records, name, version):
    if after:
        original(self, records, name, version)
    if os.name == "nt":
        os._exit(93)
    os.kill(os.getpid(), signal.SIGKILL)

with patch.object(Installation, "save_record", interrupted):
    raise SystemExit(main())
"""
        options = ["--skill", self.name]
        if command == "uninstall":
            options.append("--yes")
        result = subprocess.run([sys.executable, "-B", "-c", crash, str(root / "scripts"),
                                 "after" if committed else "before", command, *options],
                                cwd=self.root, env=self.env, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 93 if os.name == "nt" else -9, result.stderr)
        transaction, = self.ledger.parent.glob("transaction-*")
        return transaction

    def test_interrupted_first_install_moves_uncommitted_copy_out_of_discovery(self):
        transaction = self.interrupt_at_commit("install")
        target = self.skills / self.name
        self.assertTrue(target.is_dir())
        self.assertIn("Recovery preview", self.cli("recover"))
        self.assertTrue(transaction.is_dir())
        self.cli("recover", "--apply")
        self.assertFalse(target.exists())
        archive, = self.ledger.parent.glob("recovered-*")
        self.assertTrue((archive / "displaced" / "SKILL.md").is_file())
        self.assertIn("No interrupted", self.cli("recover", "--apply"))
        self.install()

    def test_interrupted_update_restores_committed_bytes_after_partial_recovery(self):
        self.install()
        source = self.changed_checkout()
        target = self.skills / self.name
        prior = (target / "SKILL.md").read_bytes()
        transaction = self.interrupt_at_commit("update", root=source)
        self.assertIn("Record the exact build ID", (target / "SKILL.md").read_text())
        target.rename(transaction / "displaced")
        self.cli("recover", "--apply")
        self.assertEqual((target / "SKILL.md").read_bytes(), prior)
        self.assertIn("update available", self.cli("list-skills", root=source))

    def test_interrupted_uninstall_restores_original_and_leaves_unrelated_files(self):
        self.install()
        bystander = self.skills / "own-notes.txt"
        bystander.write_text("unrelated")
        self.interrupt_at_commit("uninstall")
        self.assertFalse((self.skills / self.name).exists())
        self.cli("recover", "--apply")
        self.assertTrue((self.skills / self.name / "SKILL.md").is_file())
        self.assertEqual(bystander.read_text(), "unrelated")

    def test_committed_update_is_preserved_after_interruption(self):
        self.install()
        source = self.changed_checkout()
        self.interrupt_at_commit("update", committed=True, root=source)
        self.cli("recover", "--apply")
        target = self.skills / self.name / "SKILL.md"
        self.assertIn("Record the exact build ID", target.read_text())
        self.assertIn("managed 1.2.1, clean", self.cli("list-skills", root=source))

    def test_recovery_refuses_new_local_files(self):
        self.interrupt_at_commit("install")
        note = self.skills / self.name / "my-notes"
        note.write_text("keep this")
        self.assertIn("outside the recovery snapshots", self.cli("recover", "--apply", expected=1))
        self.assertEqual(note.read_text(), "keep this")

    def test_standalone_diagnostics_execute_from_unrelated_project(self):
        self.cli("install", "--profile", "complete")
        project = self.root / "another project"
        project.mkdir()
        fixtures = ROOT / "tests" / "fixtures" / "diagnostics"
        commands = (
            ("memory-optimization", "memory-report.py", "map", fixtures / "firmware.map"),
            ("cortex-m-fault-analysis", "fault-registers.py", "--core", "cortex-m3", "--cfsr", "0"),
            ("firmware-logging", "firmware-log.py", fixtures / "firmware.log"),
            ("quectel-development", "at-log.py", fixtures / "modem.log"),
            ("gnss-development", "nmea-log.py", fixtures / "observations.nmea"),
            ("yocto-development", "bitbake-log.py", fixtures / "bitbake.log"),
            ("rtos-debugging", "task-stats.py", fixtures / "tasks.csv", "--cores", "2",
             "--elapsed-ticks", "500", "--stack-unit", "words"),
            ("firmware-performance", "trace-stats.py", "latency", fixtures / "latency.csv"),
        )
        for name, script, *args in commands:
            with self.subTest(script=script):
                output = subprocess.check_output([sys.executable, "-B", self.skills / name / "scripts" / script,
                                                  *args, "--json"], cwd=project, env=self.env, text=True, timeout=10)
                self.assertIsInstance(json.loads(output), dict)

    def test_late_user_edits_in_moved_original_survive_uninstall(self):
        for filename in ("extra.txt", "SKILL.md"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory(dir=self.root) as directory:
                directory = str(Path(directory).resolve())
                env = {**self.env, "HOME": directory, "USERPROFILE": directory}
                with patch.dict(os.environ, env):
                    installation = Installation()
                    subprocess.run([sys.executable, ROOT / "scripts/deploy.py", "install", "--skill", self.name],
                                   env=env, check=True, capture_output=True)
                    target = installation.skills / self.name

                    def move_then_save(source, destination, **kwargs):
                        rename_exclusive(source, destination, **kwargs)
                        if source == target:
                            (destination / filename).write_text("late editor content")

                    with installation.locked(False), patch("deploy.rename_exclusive", move_then_save):
                        data = installation.load()
                        with self.assertRaisesRegex(ValueError, "Moved original changed"):
                            installation.change(data, self.name, data["skills"][self.name], None)
                    transaction, = installation.state.glob("transaction-*")
                    self.assertEqual((transaction / "previous" / filename).read_text(), "late editor content")
                    with self.assertRaisesRegex(ValueError, "Previous package has changed"):
                        installation.recover(installation.load(allow_interrupted=True), True)
                    self.assertEqual((transaction / "previous" / filename).read_text(), "late editor content")

    def test_clean_uninstall_preserves_later_writes_through_open_handle(self):
        self.install()
        path = self.skills / self.name / "SKILL.md"
        with path.open("a") as editor:
            if os.name == "nt":
                self.cli("uninstall", "--yes", expected=1)
                self.assertTrue(path.is_file())
                editor.write("\nedit blocked deployment\n")
            else:
                self.cli("uninstall", "--yes")
                self.assertFalse(path.exists())
                editor.write("\nlate open handle write\n")
        if os.name == "nt":
            self.assertIn("edit blocked deployment", path.read_text(encoding="utf-8"))
            self.assertIn(self.name, json.loads(self.ledger.read_text())["skills"])
            self.assertIn("modified SKILL.md", self.cli("uninstall", "--yes", expected=1))
            return
        archive, = self.ledger.parent.glob("recovered-*")
        self.assertIn("late open handle write", (archive / "previous" / "SKILL.md").read_text())
        self.assertTrue((archive / "operation.json").exists())
        self.assertFalse(list(self.ledger.parent.glob("transaction-*")))

    def test_install_preserves_empty_directory_created_at_publication(self):
        with patch.dict(os.environ, self.env):
            installation = Installation()
            release, inventory = load_release()
            target = installation.skills / self.name
            def create_then_publish(source, destination):
                if destination == target:
                    target.mkdir()
                rename_exclusive(source, destination)
            with installation.locked(False), patch("deploy.rename_exclusive", create_then_publish):
                data = installation.load()
                with self.assertRaises(FileExistsError):
                    installation.change(data, self.name, None,
                                        {"version": release["version"], "files": inventory[self.name]})
            self.assertTrue(target.is_dir())
            self.assertEqual(list(target.iterdir()), [])
            self.assertFalse(list(installation.state.glob("transaction-*")))

    def test_failed_manifest_commit_rolls_back_removal(self):
        self.install()
        args = type("Args", (), {"command": "uninstall", "dry_run": False, "skill": [self.name]})
        release, source = load_release(LIBRARY_ROOT)
        with patch.dict(os.environ, self.env):
            installation = Installation()
            data = installation.load()
            with installation.locked(False), patch("deploy.atomic_json", wraps=atomic_json) as writer:
                def fail_commit(path, payload):
                    if path == self.ledger:
                        raise OSError("simulated commit failure")
                    return atomic_json(path, payload)

                writer.side_effect = fail_commit
                with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                    self.assertFalse(operate(installation, data, release, source, args))
        self.assertTrue((self.skills / self.name / "SKILL.md").is_file())
        self.assertIn(self.name, json.loads(self.ledger.read_text())["skills"])
        self.assertEqual(list(self.ledger.parent.glob("transaction-*")), [])


if __name__ == "__main__":
    unittest.main()
