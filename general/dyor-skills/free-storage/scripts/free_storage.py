#!/usr/bin/env python3
"""free-storage: find and clear developer disk clutter on a Mac. See ../SKILL.md.

  free_storage.py scan                         report only (default)
  free_storage.py clean --only konan,npm       dry run: list what would go
  free_storage.py clean --only konan,npm --yes permanently delete it
  free_storage.py watch install|status|uninstall   auto-prune old Kotlin/Native

Settings (optional): ~/.config/free-storage/config.json
  {"projects_root": "~/Projects", "backup_dir": "~/free-storage-backups",
   "keep": ["folder-name"], "keep_kotlin": ["2.3.10"]}
"""
import argparse
import filecmp
import glob
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import time

HOME = os.path.realpath(os.path.expanduser("~"))
CONFIG = os.path.join(HOME, ".config/free-storage/config.json")
LABEL = "com.free-storage.konan"
PLIST = os.path.join(HOME, "Library/LaunchAgents", LABEL + ".plist")
KONAN_PREFIX = "kotlin-native-prebuilt-"
SKIP_DIRS = {"node_modules", ".git", "Pods", "_private", ".gradle", ".next", ".build"}
# Files a rebuild can't recreate. A build/ child holding any of these is kept.
DATA_EXT = (".mp4", ".mov", ".csv", ".tsv", ".jsonl", ".sqlite", ".jks", ".keystore", ".p12")
# Downloaded or generated trees that contain such files but are safe to lose.
GENERATED = {"SourcePackages", "intermediates", "Index.noindex", "ModuleCache.noindex"}


def load_config():
    cfg = {"projects_root": None, "backup_dir": "~/free-storage-backups",
           "keep": [], "keep_kotlin": []}
    if os.path.exists(CONFIG):
        with open(CONFIG) as f:
            cfg.update(json.load(f))
    if not cfg["projects_root"]:
        for guess in ("~/Projects", "~/DyorProjects", "~/code"):
            if os.path.isdir(os.path.expanduser(guess)):
                cfg["projects_root"] = guess
                break
    for key in ("projects_root", "backup_dir"):
        if cfg[key]:
            cfg[key] = os.path.realpath(os.path.expanduser(cfg[key]))
    return cfg


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True)
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def size_kb(path):
    out = run("du", "-skx", path).stdout.split()
    return int(out[0]) if out else 0


def human(kb):
    return "%.1f GB" % (kb / 1048576) if kb >= 104858 else "%d MB" % (kb / 1024)


def running(pattern):
    """True if another process's command line matches. Ignores this script and its parents."""
    mine, pid = set(), os.getpid()
    table = {}
    for line in run("ps", "-axo", "pid=,ppid=,command=").stdout.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3:
            table[int(parts[0])] = (int(parts[1]), parts[2])
    while pid in table and pid not in mine:
        mine.add(pid)
        pid = table[pid][0]
    return any(re.search(pattern, c) for p, (_, c) in table.items() if p not in mine)


def in_use(path):
    """True if a process has a file open (or its working directory) inside path."""
    return bool(run("lsof", "-t", "+D", path).stdout.strip())


def delete(path):
    path = os.path.abspath(path)
    parent = os.path.realpath(os.path.dirname(path))
    if not (parent == HOME or parent.startswith(HOME + os.sep)) or path == HOME:
        raise SystemExit("refusing to delete outside your home folder: " + path)
    if os.path.islink(path) or os.path.isfile(path):
        os.remove(path)
    else:
        shutil.rmtree(path)


# ---------- project files ----------

def walk_projects(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and d not in ("build", "archive")]
        yield base, dirs, files


def kotlin_versions_used(root):
    """Kotlin versions referenced by version catalogs, Gradle scripts and gradle.properties."""
    used = {}
    ver = r"\d+\.\d+\.\d+(?:-[A-Za-z0-9.]+)?"
    for base, _, files in walk_projects(root):
        for name in files:
            path = os.path.join(base, name)
            is_toml = name.endswith(".versions.toml")
            if not (is_toml or name.endswith((".gradle", ".gradle.kts")) or name == "gradle.properties"):
                continue
            try:
                with open(path, errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            found = set()
            if is_toml:
                table = dict(re.findall(r'^\s*([\w.-]+)\s*=\s*"([^"]+)"', text, re.M))
                for line in text.splitlines():
                    if "org.jetbrains.kotlin." in line or re.search(r'"org\.jetbrains\.kotlin:', line):
                        ref = re.search(r'version\.ref\s*=\s*"([^"]+)"', line)
                        inline = re.search(r'\bversion\s*=\s*"(%s)"' % ver, line)
                        if ref and ref.group(1) in table:
                            found.add(table[ref.group(1)])
                        if inline:
                            found.add(inline.group(1))
                found.update(v for k, v in table.items() if k.lower() in ("kotlin", "kotlinversion", "kotlin-version"))
            elif name == "gradle.properties":
                found.update(re.findall(r"^\s*kotlin[._]?[Vv]ersion\s*=\s*(%s)" % ver, text, re.M))
            else:
                found.update(re.findall(
                    r"(?:kotlin\([\"'][\w.-]+[\"']\)|org\.jetbrains\.kotlin\.[\w.-]+[\"']\)?)\s*version\s*\(?[\"'](%s)[\"']" % ver, text))
                found.update(re.findall(r"kotlin[_-]?[Vv]ersion\s*=\s*[\"'](%s)[\"']" % ver, text))
            for v in found:
                used.setdefault(v, os.path.relpath(path, root))
    return used


def version_key(v):
    nums, _, pre = v.partition("-")
    return ([int(n) for n in nums.split(".") if n.isdigit()], pre == "", pre)


# ---------- categories: each returns [(path, note)] ----------

def t_konan(cfg):
    data = os.path.realpath(os.environ.get("KONAN_DATA_DIR") or os.path.join(HOME, ".konan"))
    installed = {}
    for path in glob.glob(os.path.join(data, KONAN_PREFIX + "*")):
        m = re.match(KONAN_PREFIX + r"(?:macos|linux|windows)-(?:aarch64|x86_64)-(.+)$", os.path.basename(path))
        if m and os.path.isdir(path):
            installed[m.group(1)] = path
    if not installed:
        return []
    root = cfg["projects_root"]
    used = kotlin_versions_used(root) if root and os.path.isdir(root) else {}
    if not used:
        print("  konan: no Kotlin versions found under %s, so nothing is removed. Set projects_root." % root)
        return []
    keep = set(used) | set(cfg["keep_kotlin"]) | {max(installed, key=version_key)}
    out = []
    for v in sorted(set(installed) - keep, key=version_key):
        if time.time() - os.path.getmtime(installed[v]) < 86400:
            print("  konan: %s arrived in the last 24 hours, keeping it" % v)
        elif in_use(installed[v]):
            print("  konan: %s is in use, keeping it" % v)
        else:
            out.append((installed[v], "Kotlin " + v + ", no project references it"))
    return out


def protected_children(build):
    """Top-level children of a build folder that hold data a rebuild can't recreate."""
    kept = set()
    for child in os.listdir(build):
        path = os.path.join(build, child)
        if child.lower().endswith(DATA_EXT):
            kept.add(child)
            continue
        for _, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in GENERATED and not d.endswith((".app", ".xcarchive"))]
            if any(f.lower().endswith(DATA_EXT) for f in files):
                kept.add(child)
                break
    return kept


def t_builds(cfg):
    root = cfg["projects_root"]
    if not root or not os.path.isdir(root):
        return []
    out = []
    for base, dirs, _ in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if "build" not in dirs:
            continue
        dirs.remove("build")  # never descend into a build folder looking for more
        build = os.path.join(base, "build")
        if os.path.islink(build) or run("git", "-C", base, "rev-parse", "--is-inside-work-tree").returncode:
            continue
        tracked = run("git", "-C", base, "ls-files", "--", "build")
        if tracked.returncode or tracked.stdout.strip():
            continue
        if run("git", "-C", base, "check-ignore", "-q", "build/").returncode:
            continue
        if run("find", build, "-type", "f", "-mmin", "-30", "-print", "-quit").stdout.strip():
            print("  builds: changed in the last 30 minutes, keeping " + os.path.relpath(build, root))
            continue
        kept = protected_children(build) | (set(cfg["keep"]) & set(os.listdir(build)))
        if os.path.basename(build) in cfg["keep"]:
            continue
        if not kept:
            out.append((build, ""))
        else:
            print("  builds: keeping %s in %s" % (", ".join(sorted(kept)), os.path.relpath(build, root)))
            out.extend((os.path.join(build, c), "") for c in sorted(os.listdir(build))
                       if c not in kept and os.path.isdir(os.path.join(build, c)))
    return out


def existing(*patterns):
    out = []
    for pat in patterns:
        out.extend((p, "") for p in sorted(glob.glob(os.path.join(HOME, pat))))
    return out


def unless(pattern, why, paths):
    if paths and running(pattern):
        print("  skipped: " + why)
        return []
    return paths


def t_gradle(cfg):
    return unless(r"GradleDaemon|KotlinCompileDaemon|GradleWrapperMain",
                  "Gradle is running (stop it with ./gradlew --stop)", existing(".gradle/caches"))


def t_derived(cfg):
    return unless(r"/MacOS/Xcode$|xcodebuild", "Xcode is running", existing("Library/Developer/Xcode/DerivedData"))


def t_npm(cfg):
    return unless(r"\bnpm (install|ci|exec)\b|\.npm/_npx", "npm is in use", existing(".npm/_cacache", ".npm/_npx"))


def t_ide_old(cfg):
    current = set()
    for app in glob.glob("/Applications/Android Studio*.app") + glob.glob(HOME + "/Applications/Android Studio*.app"):
        try:
            with open(app + "/Contents/Resources/product-info.json") as f:
                current.add(json.load(f)["dataDirectoryName"])
        except (OSError, KeyError, ValueError):
            print("  ide-old: can't read the version of %s, so nothing is removed" % app)
            return []
    if not current:
        return []
    return [(p, "") for p, _ in existing("Library/Caches/Google/AndroidStudio*")
            if os.path.basename(p) not in current and not in_use(p)]


def t_jetbrains(cfg):
    return unless(r"(Fleet|IntelliJ IDEA)[^/]*\.app/Contents/MacOS", "a JetBrains IDE is running",
                  existing("Library/Caches/JetBrains"))


def t_chrome(cfg):
    return unless(r"/MacOS/Google Chrome$", "Chrome is running", existing("Library/Caches/Google/Chrome"))


def t_spotify(cfg):
    return unless(r"Spotify\.app/Contents/MacOS", "Spotify is running", existing("Library/Caches/com.spotify.client"))


CATEGORIES = {
    "builds": ("Git-ignored build/ folders in your projects", t_builds),
    "konan": ("Kotlin/Native compilers no project references", t_konan),
    "gradle": ("Gradle caches", t_gradle),
    "derived-data": ("Xcode DerivedData", t_derived),
    "npm": ("npm download cache", t_npm),
    "ide-old": ("Caches of Android Studio versions not installed", t_ide_old),
    "jetbrains": ("JetBrains caches (IntelliJ, Fleet)", t_jetbrains),
    "chrome": ("Chrome cache", t_chrome),
    "spotify": ("Spotify cache", t_spotify),
}

# Reported, never deleted by this script: each needs a human decision.
REVIEW = [
    ("iOS simulator system cache", "/Library/Developer/CoreSimulator/Caches", "xcrun simctl runtime dyld_shared_cache remove --all"),
    ("iOS simulator runtimes", "/System/Library/AssetsV2/com_apple_MobileAsset_iOSSimulatorRuntime", "xcrun simctl runtime list / delete <id>"),
    ("Simulator devices", "~/Library/Developer/CoreSimulator/Devices", "xcrun simctl delete <udid>"),
    ("iPhone debugging files", "~/Library/Developer/Xcode/iOS DeviceSupport", "return when the phone reconnects"),
    ("Android NDKs", "~/Library/Android/sdk/ndk", "Android Studio > SDK Manager"),
    ("Android system images", "~/Library/Android/sdk/system-images", "SDK Manager; check which your emulators use"),
    ("Android emulators", "~/.android/avd", "Android Studio > Device Manager"),
    ("Claude virtual machine", "~/Library/Application Support/Claude/vm_bundles", "downloads again if needed"),
    ("Docker data", "~/Library/Containers/com.docker.docker", "may hold databases"),
]


def backup(paths, cfg):
    """Copy release files out of build folders before they go. Raises if a copy fails."""
    wanted = []
    for top in paths:
        for base, dirs, files in os.walk(top):
            for d in [d for d in dirs if d.endswith(".xcarchive")]:
                wanted.append(os.path.join(base, d))
                dirs.remove(d)
            dirs[:] = [d for d in dirs if d not in ("intermediates", "SourcePackages")]
            for f in files:
                if f == "mapping.txt" or f.endswith((".aab", ".ipa")) or (f.endswith(".apk") and "release" in f):
                    wanted.append(os.path.join(base, f))
    if not wanted:
        return
    dest_root = os.path.join(cfg["backup_dir"], time.strftime("%Y-%m-%d-%H%M%S"))
    for src in wanted:
        dest = os.path.join(dest_root, os.path.relpath(src, cfg["projects_root"]))
        os.makedirs(os.path.dirname(dest), mode=0o700, exist_ok=True)
        if os.path.isdir(src):
            shutil.copytree(src, dest, symlinks=True)
            ok = run("diff", "-rq", src, dest).returncode == 0
        else:
            shutil.copy2(src, dest)
            ok = filecmp.cmp(src, dest, shallow=False)
        if not ok:
            raise SystemExit("backup did not match, nothing deleted: " + src)
    print("Backed up %d release files to %s" % (len(wanted), dest_root))


def backup_local_history(paths, cfg):
    stamp = time.strftime("%Y-%m-%d-%H%M%S")
    for top in paths:
        for hist in [os.path.join(top, "LocalHistory")] + glob.glob(os.path.join(top, "*", "LocalHistory")):
            if os.path.isdir(hist):
                name = os.path.basename(os.path.dirname(hist))
                shutil.copytree(hist, os.path.join(cfg["backup_dir"], stamp, "ide-local-history", name))


def free_space():
    st = os.statvfs(HOME)
    return human(st.f_bavail * st.f_frsize // 1024)


def collect(cfg, names):
    result = {}
    for name in names:
        result[name] = [(p, note, size_kb(p)) for p, note in CATEGORIES[name][1](cfg)]
    return result


def scan(cfg):
    print("Free space: %s   Projects: %s\n" % (free_space(), cfg["projects_root"]))
    found = collect(cfg, CATEGORIES)
    print("\nCan be cleared (rebuilt or downloaded again):")
    for name, items in sorted(found.items(), key=lambda kv: -sum(i[2] for i in kv[1])):
        total = sum(i[2] for i in items)
        if total:
            print("  %-13s %9s  %s" % (name, human(total), CATEGORIES[name][0]))
    print("\nYour call (this script never deletes these):")
    for label, path, how in REVIEW:
        full = os.path.expanduser(path)
        if os.path.isdir(full):
            print("  %9s  %s - %s" % (human(size_kb(full)), label, how))
    print("\nSizes come from du; copy-on-write clones can make the space recovered smaller.")


def clean(cfg, names, yes):
    found = collect(cfg, names)
    items = [i for group in found.values() for i in group]
    if not items:
        print("Nothing to remove.")
        return
    for path, note, kb in items:
        print("  %9s  %s  %s" % (human(kb), path.replace(HOME, "~"), note))
    print("Total: " + human(sum(i[2] for i in items)))
    if not yes:
        print("Dry run. Add --yes to delete these permanently.")
        return
    if "builds" in found:
        backup([i[0] for i in found["builds"]], cfg)
    ide = [i[0] for n in ("ide-old", "jetbrains") for i in found.get(n, [])]
    backup_local_history(ide, cfg)
    before, failed = free_space(), 0
    for path, _, _ in items:
        try:
            delete(path)
        except OSError as e:
            failed += 1
            print("  could not fully remove %s: %s" % (path, e))
    print("Free space: %s -> %s%s" % (before, free_space(), "  (%d failed)" % failed if failed else ""))


# ---------- automatic Kotlin/Native pruning ----------

def watch(action):
    domain = "gui/%d" % os.getuid()
    if action == "status":
        loaded = run("launchctl", "print", domain + "/" + LABEL).returncode == 0
        print("installed: %s   loaded: %s" % (os.path.exists(PLIST), loaded))
        return
    run("launchctl", "bootout", domain + "/" + LABEL)
    if action == "uninstall":
        if os.path.exists(PLIST):
            os.remove(PLIST)
        print("Removed the Kotlin/Native watcher.")
        return
    konan = os.path.join(HOME, ".konan")
    log = os.path.join(HOME, "Library/Logs/free-storage-konan.log")
    os.makedirs(os.path.dirname(PLIST), exist_ok=True)
    with open(PLIST, "wb") as f:
        plistlib.dump({
            "Label": LABEL,
            "ProgramArguments": ["/usr/bin/python3", os.path.realpath(__file__), "clean", "--only", "konan", "--yes"],
            # Fires when a version folder is added to ~/.konan; weekly run catches
            # versions that were still in use at that moment.
            "WatchPaths": [konan],
            "StartCalendarInterval": {"Weekday": 1, "Hour": 12, "Minute": 0},
            "ThrottleInterval": 600,
            "StandardOutPath": log,
            "StandardErrorPath": log,
        }, f)
    result = run("launchctl", "bootstrap", domain, PLIST)
    if result.returncode:
        raise SystemExit("launchctl failed: " + result.stderr.strip())
    print("Watching %s. Log: %s" % (konan, log))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("scan")
    c = sub.add_parser("clean")
    c.add_argument("--only", required=True, help="comma-separated: " + ",".join(CATEGORIES))
    c.add_argument("--yes", action="store_true", help="actually delete")
    sub.add_parser("watch").add_argument("action", choices=["install", "status", "uninstall"])
    args = ap.parse_args()
    if args.cmd == "watch":
        return watch(args.action)
    cfg = load_config()
    if args.cmd == "clean":
        names = [n.strip() for n in args.only.split(",") if n.strip()]
        unknown = [n for n in names if n not in CATEGORIES]
        if unknown:
            sys.exit("unknown category: " + ", ".join(unknown))
        return clean(cfg, names, args.yes)
    scan(cfg)


if __name__ == "__main__":
    main()
