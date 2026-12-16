"""Create a new Android app from the starter template: Kotlin, Jetpack Compose, Room, DataStore, navigation, light and
dark themes, unit tests (including Robolectric and Compose UI tests), R8 on in release, a CLAUDE.md and GitHub CI.

  python new_app.py <folder> --package com.yourname.app --name "My App" [--no-ci] [--git]

The folder must not exist or must be empty. The package name is permanent on Google Play: pick it before you register
anything (Firebase, Play Console). --git runs `git init`, stages the files and marks gradlew executable, but does not
commit. Afterwards: cd <folder> && ./gradlew :app:testDebugUnitTest :app:assembleDebug
"""
import argparse
import os
import re
import shutil
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TEMPLATE = os.path.join(SKILL, "templates", "starter")
CI_TEMPLATE = os.path.join(SKILL, "templates", "android-ci.yml")
OLD_PACKAGE = "com.example.starter"
OLD_NAME = "Starter"
TEXT_EXT = (".kt", ".kts", ".xml", ".md", ".toml", ".properties", ".pro", ".yml")
SKIP_DIRS = {"build", ".gradle", ".kotlin", ".idea"}
KEYWORDS = set("""abstract as assert boolean break byte case catch char class const continue default do double else
enum extends false final finally float for fun goto if implements import in instanceof int interface is long native new
null object package private protected public return short static strictfp super switch synchronized this throw throws
transient true try typealias typeof val var void volatile when while""".split())


def check_package(package):
    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", package):
        return "use lowercase segments separated by dots, each starting with a letter, e.g. com.yourname.notes"
    bad = [s for s in package.split(".") if s in KEYWORDS]
    if bad:
        return f"{', '.join(bad)} is a Java or Kotlin keyword"
    return None


def class_prefix(name):
    words = re.findall(r"[A-Za-z0-9]+", name)
    prefix = "".join(w[:1].upper() + w[1:] for w in words)
    if not prefix or not prefix[0].isalpha() or not prefix.isascii():
        return "App"
    return prefix


def xml_text(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "\\'").replace('"', '\\"')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--package", required=True, help="applicationId and Kotlin package, e.g. com.yourname.notes")
    p.add_argument("--name", required=True, help='app name shown under the icon, e.g. "My Notes"')
    p.add_argument("--no-ci", action="store_true", help="leave out .github/workflows/android-ci.yml")
    p.add_argument("--git", action="store_true", help="git init and stage the files (no commit)")
    a = p.parse_args()

    problem = check_package(a.package)
    if problem:
        sys.exit(f"package {a.package!r}: {problem}")
    if a.package.startswith("com.example."):
        print("note: Google Play refuses packages under com.example; fine for a try-out, change it before you register.")
    dest = os.path.abspath(a.folder)
    if os.path.exists(dest) and os.listdir(dest):
        sys.exit(f"{dest} exists and is not empty; choose a new folder")
    if not os.path.isdir(TEMPLATE):
        sys.exit(f"template not found at {TEMPLATE}")
    prefix = class_prefix(a.name)

    shutil.copytree(TEMPLATE, dest, dirs_exist_ok=True,
                    ignore=lambda d, names: [n for n in names if n in SKIP_DIRS or n == "local.properties"])

    # Move the sources into the new package's folders.
    old_path = OLD_PACKAGE.replace(".", os.sep)
    new_path = a.package.replace(".", os.sep)
    for source_set in ("main", "test", "androidTest"):
        java = os.path.join(dest, "app", "src", source_set, "java")
        src = os.path.join(java, old_path)
        if os.path.isdir(src):
            target = os.path.join(java, new_path)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.move(src, target)
            # Remove the now-empty com/example folders.
            parent = os.path.dirname(src)
            while parent != java and os.path.isdir(parent) and not os.listdir(parent):
                os.rmdir(parent)
                parent = os.path.dirname(parent)

    # Rename the package, the app name and the class prefix in every text file.
    for root, _, files in os.walk(dest):
        for f in files:
            if not f.endswith(TEXT_EXT):
                continue
            path = os.path.join(root, f)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            text = text.replace(f'<string name="app_name">{OLD_NAME}</string>',
                                f'<string name="app_name">{xml_text(a.name)}</string>')
            text = text.replace(f'rootProject.name = "{OLD_NAME}"', f'rootProject.name = "{prefix}"')
            text = text.replace(f"# {OLD_NAME}\n", f"# {a.name}\n")
            text = text.replace(OLD_PACKAGE, a.package).replace(OLD_NAME, prefix)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            if OLD_NAME in f:
                os.rename(path, os.path.join(root, f.replace(OLD_NAME, prefix)))

    if not a.no_ci:
        workflows = os.path.join(dest, ".github", "workflows")
        os.makedirs(workflows, exist_ok=True)
        shutil.copy(CI_TEMPLATE, os.path.join(workflows, "android-ci.yml"))
        scripts = os.path.join(dest, ".github", "scripts")
        os.makedirs(scripts, exist_ok=True)
        shutil.copy(os.path.join(HERE, "test_report.py"), os.path.join(scripts, "test_report.py"))

    gradlew = os.path.join(dest, "gradlew")
    os.chmod(gradlew, os.stat(gradlew).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    if a.git:
        for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"],
                    # Windows does not keep the executable bit; CI on Linux needs it (exit code 126 otherwise).
                    ["git", "update-index", "--chmod=+x", "gradlew"]):
            subprocess.run(cmd, cwd=dest, check=True)

    print(f"Created {a.name} ({a.package}) in {dest}")
    print(f"  classes: {prefix}App, {prefix}Theme; template screens: items list, edit item, settings")
    print("Next:")
    print(f"  cd {dest}")
    print("  ./gradlew :app:testDebugUnitTest :app:assembleDebug")
    print("  then replace the Item model with the app's own data (recipes/README.md lists ready features)")


if __name__ == "__main__":
    main()
