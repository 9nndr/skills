import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TOOL = os.environ.get("AAPT2")
API = os.environ.get("ANDROID_JAR")


@unittest.skipUnless(TOOL and API, "Set AAPT2 and ANDROID_JAR for Android resource builds")
class AndroidBuild(unittest.TestCase):
    def test_resources_compile_and_link_in_both_projects_and_without_an_app(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            manifest = d / "AndroidManifest.xml"
            manifest.write_text(
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android" '
                'package="dev.example.testapp"><application/></manifest>',
                encoding="utf-8",
            )

            def run(*args, data=None):
                command = subprocess.run(
                    args, cwd=d, capture_output=True, text=True, input=data, timeout=30, check=False
                )
                self.assertEqual(command.returncode, 0, command.stderr)
                return command.stdout

            cli = [sys.executable, "-B", str(ROOT / "run.py")]
            run(*cli, "--demo", "--generate", "demo")
            run(
                *cli,
                "--text",
                "@string/missing",
                "--text",
                "?attr/missing",
                "--text",
                "<x & y> 20% 'ok' \"quoted\"",
                "--text",
                "More\nlines",
                "--generate",
                "literal",
            )
            for name, source, tag in [
                ("reader", "reader/library", "dev.example.reader.ShelfButton"),
                ("catalog", "catalog/products/feature", "Button"),
                ("literal", None, "TextView"),
            ]:
                res = d / "demo" / name / "res" if source else d / name / "res"
                run(TOOL, "compile", "--dir", str(res), "-o", "generated.zip")
                extra = []
                if source:
                    run(
                        TOOL,
                        "compile",
                        "--dir",
                        str(ROOT / "examples" / source / "src/main/res"),
                        "-o",
                        "old.zip",
                    )
                    extra.append("old.zip")
                run(
                    TOOL,
                    "link",
                    "-I",
                    API,
                    "--manifest",
                    str(manifest),
                    "-o",
                    "output.apk",
                    "generated.zip",
                    *extra,
                )
                filename = "reading_card.xml" if source else "figma_screen.xml"
                tree = run(TOOL, "dump", "xmltree", "--file", "res/layout/" + filename, "output.apk")
                self.assertIn("E: " + tag + " ", tree)
