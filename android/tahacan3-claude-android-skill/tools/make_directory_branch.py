"""Build the `directory` branch: the edition submitted to the Claude plugin directory.

The directory accepts hooks, scripts and programs only from verified organizations, so this edition keeps the skill,
its references and the CI template, and drops the hook, the scripts, the agent that relies on them, tests and evals.
It is rebuilt from the current commit each time (the branch is generated; do not edit it by hand).

Run from the repository root after a release:  python tools/make_directory_branch.py  then  git push -f origin directory
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = "https://github.com/tahacan3/claude-android-skill"
DIRECTORY_NAME = "android-field-guide"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DROP = ["hooks", "agents", "tests", "evals", "tools", ".github", "skills/android/scripts", "CHANGELOG.md",
        # the starter's Gradle wrapper is a program; `gradle wrapper` or Android Studio recreates it
        "skills/android/templates/starter/gradlew", "skills/android/templates/starter/gradlew.bat",
        "skills/android/templates/starter/gradle/wrapper/gradle-wrapper.jar"]


def git(*args, cwd=ROOT):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def replace(text, old, new, path):
    if old not in text:
        sys.exit(f"{path}: expected text not found, update this script:\n{old[:120]}")
    return text.replace(old, new)


def edit(path, *pairs):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for old, new in pairs:
        text = replace(text, old, new, path)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    head = git("rev-parse", "--short", "HEAD").strip()
    work = tempfile.mkdtemp(prefix="android-directory-")
    shutil.rmtree(work)
    git("worktree", "add", "--force", "-B", "directory", work, "HEAD")
    try:
        os.chdir(work)
        for d in DROP:
            if os.path.exists(d):
                git("rm", "-r", "-q", d, cwd=work)

        skill = "skills/android/SKILL.md"
        edit(skill,
             (" Includes scripts to sign a release APK with the debug key, drive the UI by visible text, scan logcat"
              " for crashes and back up app data on an emulator.", ""),
             ("Scripts (run with `bash` or `python`; each prints `--help`):\n",
              "This is the plugin directory edition. It has no scripts, hook or agent. Where a reference mentions a\n"
              "file under `scripts/`, use the plain `adb`, `apksigner` or Gradle commands that the reference describes\n"
              f"instead. The full edition with these scripts is at {REPO}.\n\n"
              "Scripts of the full edition:\n"),
             ("When the\nskill is installed as a plugin, a hook enforces rules 1 and 2 for adb and Gradle commands; if it"
              " refuses a command,\ndo not look for a way around it: use the emulator, or tell the user what they would"
              " need to run themselves.",
              "Nothing\nenforces them in this edition, so check every adb and Gradle command against rules 1 and 2"
              " before running it."),
             ("When the skill is installed as a plugin, hand this to the `release-verifier` agent: it runs these steps"
              " on an\nemulator and returns a short report, keeping Gradle and logcat output out of the conversation."
              " Give it the project\ndirectory, the package and the flows to walk. Read its report and look at the"
              " screenshots it lists before saying the\nbuild works.\n\n", ""),
             ("then `bash scripts/sign_with_debug_key.sh <unsigned.apk> <out.apk>`.",
              "then zipalign and sign it with the debug keystore (`release-build-and-r8.md`)."),
             ("with `python scripts/ui_drive.py` (tap by text, screenshot each screen)",
              "(`device-testing.md`: tap by text, screenshot each screen)"),
             ("3. Create the project from the starter: `python scripts/new_app.py <folder> --package <id> --name"
              " \"<App Name>\"`.\n   It already has",
              "3. Create the project from the starter: copy `templates/starter/`, rename the package folders and"
              " `com.example.starter`,\n   `Starter` and `StarterApp`, set `app_name`, and run `gradle wrapper"
              " --gradle-version 9.9.3` once (or open it in\n   Android Studio). It already has"),
             ("`python scripts/ui_drive.py --serial emulator-5554 crashes --package <package>` must report zero lines.",
              "`adb -s emulator-5554 logcat -d` must show no `FATAL EXCEPTION` for the app."),
             )

        # The directory flags `eval "$(...)"` as download-and-run; the script it runs is not in this edition anyway.
        edit("skills/android/references/device-testing.md",
             ("Set up the tools once per shell: `eval \"$(bash scripts/find_sdk.sh)\"` exports `ANDROID_SDK`, `ADB`,"
              " `BUILD_TOOLS`\nand `JAVA_HOME` when it finds them.",
              "Set up the tools once per shell: point `ADB` at `platform-tools/adb` in the Android SDK (Android Studio"
              " shows the SDK\npath under Settings > Languages & Frameworks > Android SDK), and `BUILD_TOOLS` at the"
              " newest folder in\n`build-tools/`."),
             )

        with open("README.md", encoding="utf-8") as f:
            readme = f.read()
        why = re.search(r"## Why\n.*?(?=\n## )", readme, re.S).group(0)
        covers = re.search(r"## What it covers\n.*?(?=\n## )", readme, re.S).group(0)
        covers = "\n".join(l for l in covers.splitlines() if "release-verifier" not in l)
        build = re.search(r"## Build an app with it\n.*?(?=\n## )", readme, re.S).group(0)
        # Commands are named after the plugin, which is renamed in this edition.
        build, covers = (t.replace("/android:", f"/{DIRECTORY_NAME}:") for t in (build, covers))
        with open("README.md", "w", encoding="utf-8", newline="\n") as f:
            f.write(
                "# claude-android-skill (plugin directory edition)\n\n"
                "**One skill that takes Claude Code through the whole life of a native Android app** (Kotlin, Jetpack"
                " Compose):\nfrom the first idea to a Google Play release and the revenue after it.\n\n"
                "This edition holds the skill and its references. The full edition on GitHub adds helper scripts,"
                " a hook that\nrefuses destructive adb commands on a real phone, and a release-verifier agent:"
                f" {REPO}\n\n## Install\n\nIn Claude Code, install it from the plugin directory, or the full edition"
                f" with:\n\n```\n/plugin install android --marketplace tahacan3/claude-android-skill\n```\n\n{build}\n\n{why}\n\n{covers}\n\n## License\n\nMIT License - see [LICENSE](LICENSE). Free to use, modify, and distribute."
                " The only requirement is including the\nlicense notice.\n")

        # The directory refuses a plugin named only after a public project ("android").
        for manifest in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
            edit(manifest, ('"name": "android",', f'"name": "{DIRECTORY_NAME}",'))

        git("add", "-A", cwd=work)
        git("commit", "-q", "-m", f"Directory edition of {head}", cwd=work)
        print(f"Built branch 'directory' from {head}. Push with: git push -f origin directory")
    finally:
        os.chdir(ROOT)
        git("worktree", "remove", "--force", work)


if __name__ == "__main__":
    main()
