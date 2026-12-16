"""Drive an Android app over adb by visible text: list texts, tap, wait, screenshot, scan logcat for crashes.

Examples:
  python ui_drive.py --serial emulator-5554 texts
  python ui_drive.py --serial emulator-5554 tap "Save" --shot out/after-save.png
  python ui_drive.py --serial emulator-5554 wait "Today's progress" --timeout 10
  python ui_drive.py --serial emulator-5554 shot out/screen.png
  python ui_drive.py --serial emulator-5554 type "Morning walk" --into "Name"
  python ui_drive.py --serial emulator-5554 scroll down --times 2
  python ui_drive.py --serial emulator-5554 scroll-to "Delete account"
  python ui_drive.py --serial emulator-5554 key back
  python ui_drive.py --serial emulator-5554 clear-log
  python ui_drive.py --serial emulator-5554 crashes --package com.example.app

adb is taken from --adb, then $ADB_NATIVE, then $ADB, then "adb" on PATH (see find_sdk.sh). --serial is required on
purpose: with a phone and an emulator attached, a command without it may hit the user's phone.

`type` uses `adb shell input text` for ASCII. Other text (Turkish letters, emoji) goes through the clipboard on an
emulator: a small helper (clip/Clip.java) is compiled once with the SDK's javac and d8, pushed to the emulator, puts the
text on the clipboard, and the script presses Paste. It refuses this on a real phone, where it would overwrite the
user's clipboard. It needs an SDK platform, build-tools and a JDK (JAVA_HOME).

Matching: exact text or content description first, then prefix, then substring. Compose exposes both to the
accessibility tree, so most buttons can be found by their label.
"""
import argparse
import base64
import hashlib
import tempfile
import html
import os
import re
import shutil
import subprocess
import sys
import time

CRASH_PATTERNS = re.compile(
    r"FATAL EXCEPTION|ClassNotFoundException|NoSuchMethodError|NoSuchFieldException|"
    r"Resources\$NotFoundException|SerializationException|ANR in "
)
SHELL_SPECIAL = set("()<>|;&*\\~\"'`$?#![]{}")
NODE = re.compile(r"<node [^>]*>")
BOUNDS = re.compile(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"')


def find_adb(explicit):
    for cand in (explicit, os.environ.get("ADB_NATIVE"), os.environ.get("ADB"), shutil.which("adb")):
        if cand and (os.path.isfile(cand) or shutil.which(cand)):
            return cand
    sys.exit("adb not found: pass --adb or run `eval \"$(bash find_sdk.sh)\"` first")


class Device:
    def __init__(self, adb, serial):
        self.adb, self.serial = adb, serial

    def run(self, *args, check=False):
        res = subprocess.run([self.adb, "-s", self.serial, *args], capture_output=True)
        if check and res.returncode != 0:
            sys.exit(f"adb {' '.join(args)} failed: {res.stderr.decode('utf-8', 'replace').strip()}")
        return res

    def nodes(self):
        """(text, desc, center_x, center_y) for every node in the current window."""
        for _ in range(3):  # dump fails while the UI is animating ("could not get idle state")
            self.run("shell", "uiautomator", "dump", "/sdcard/window_dump.xml")
            xml = self.run("exec-out", "cat", "/sdcard/window_dump.xml").stdout.decode("utf-8", "replace")
            if "<hierarchy" in xml:
                break
            time.sleep(1)
        else:
            sys.exit("uiautomator dump failed")
        out = []
        for m in NODE.finditer(xml):
            node = m.group(0)
            text = re.search(r' text="([^"]*)"', node)
            desc = re.search(r' content-desc="([^"]*)"', node)
            b = BOUNDS.search(node)
            if not b:
                continue
            x1, y1, x2, y2 = map(int, b.groups())
            out.append((unescape(text.group(1) if text else ""), unescape(desc.group(1) if desc else ""),
                        (x1 + x2) // 2, (y1 + y2) // 2))
        return out

    def find(self, label):
        nodes = self.nodes()
        for match in (lambda s: s == label, lambda s: s.startswith(label), lambda s: label in s):
            for text, desc, x, y in nodes:
                if (text and match(text)) or (desc and match(desc)):
                    return x, y
        return None

    def size(self):
        """(width, height) in pixels; an override from `wm size` wins over the physical size."""
        out = self.run("shell", "wm", "size", check=True).stdout.decode()
        sizes = dict(re.findall(r"(Physical|Override) size: (\d+x\d+)", out))
        w, h = (sizes.get("Override") or sizes["Physical"]).split("x")
        return int(w), int(h)

    def swipe(self, direction):
        w, h = self.size()
        x, top, bottom = w // 2, int(h * 0.3), int(h * 0.7)
        # "down" moves the content up to reveal what is below: drag from bottom to top.
        y1, y2 = (bottom, top) if direction == "down" else (top, bottom)
        self.run("shell", "input", "swipe", str(x), str(y1), str(x), str(y2), "300", check=True)
        time.sleep(0.6)

    def type_text(self, text):
        if any(ord(c) > 126 for c in text):
            self.paste_text(text)
            return
        # The device shell parses the argument again: escape its special characters; %s is a space.
        escaped = "".join("\\" + c if c in SHELL_SPECIAL else c for c in text).replace(" ", "%s")
        self.run("shell", "input", "text", escaped, check=True)

    def paste_text(self, text):
        if not re.match(r"^emulator-\d+$", self.serial):
            sys.exit("text outside ASCII is typed through the clipboard, which would overwrite the clipboard on a real "
                     "phone; use an emulator or ASCII text")
        dex = build_clip_dex(self.adb)
        remote = "/data/local/tmp/ui_drive_clip.dex"
        self.run("push", dex, remote, check=True)
        b64 = base64.b64encode(text.encode("utf-8")).decode()
        res = self.run("shell", f"CLASSPATH={remote} app_process / Clip {b64}", check=True)
        if b"ok" not in res.stdout:
            sys.exit("clipboard helper failed: " + (res.stdout + res.stderr).decode("utf-8", "replace").strip())
        self.run("shell", "input", "keyevent", "KEYCODE_PASTE", check=True)

    def screenshot(self, path):
        data = self.run("exec-out", "screencap", "-p", check=True).stdout
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        print(f"screenshot: {path}")


def newest(directory, prefix=""):
    """Highest-versioned entry in a directory (35.0.0 < 36.0.0, android-36 < android-37.0)."""
    names = [d for d in os.listdir(directory) if d.startswith(prefix)] if os.path.isdir(directory) else []
    key = lambda d: [int(x) if x.isdigit() else 0 for x in re.split(r"[-.]", d[len(prefix):])]
    return os.path.join(directory, max(names, key=key)) if names else None


def build_clip_dex(adb):
    """Compile clip/Clip.java to a dex once per source version; cached in the temp directory.

    The SDK is found from adb's own location (<sdk>/platform-tools/adb), which is the path this process can see.
    """
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clip", "Clip.java")
    digest = hashlib.sha256(open(src, "rb").read()).hexdigest()[:12]
    out_dir = os.path.join(tempfile.gettempdir(), f"ui_drive_clip_{digest}")
    dex = os.path.join(out_dir, "classes.dex")
    if os.path.isfile(dex):
        return dex
    sdk = os.path.dirname(os.path.dirname(os.path.abspath(shutil.which(adb) or adb)))
    platform, tools = newest(os.path.join(sdk, "platforms"), "android-"), newest(os.path.join(sdk, "build-tools"))
    jdk = os.environ.get("JAVA_HOME")
    javac = os.path.join(jdk, "bin", "javac.exe" if os.name == "nt" else "javac") if jdk else shutil.which("javac")
    if not (platform and tools and javac and os.path.exists(javac)):
        sys.exit(f"typing non-ASCII text needs an SDK platform and build-tools under {sdk} and a JDK (JAVA_HOME); "
                 'run eval "$(bash find_sdk.sh)" first')
    android_jar = os.path.join(platform, "android.jar")
    d8 = os.path.join(tools, "d8.bat" if os.name == "nt" else "d8")
    os.makedirs(out_dir, exist_ok=True)
    for cmd in ([javac, "-nowarn", "--release", "8", "-cp", android_jar, "-d", out_dir, src],
                [d8, "--min-api", "26", "--output", out_dir, os.path.join(out_dir, "Clip.class")]):
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode != 0:
            sys.exit(f"building the clipboard helper failed: {res.stderr.decode('utf-8', 'replace').strip()}")
    return dex


def unescape(s):
    # uiautomator writes XML entities, including numeric ones for emoji (&#128167;).
    return html.unescape(s)


def package_pids(log, package):
    pids = set(re.findall(r"Start proc (\d+):" + re.escape(package) + r"[/:]", log))
    return pids


def crash_lines(dev, package):
    log = dev.run("logcat", "-d", "-v", "threadtime").stdout.decode("utf-8", "replace")
    if package:
        current = dev.run("shell", "pidof", package).stdout.decode().split()
        pids = package_pids(log, package) | set(current)
    lines = []
    for line in log.splitlines():
        if not CRASH_PATTERNS.search(line):
            continue
        if package:
            parts = line.split()
            pid = parts[2] if len(parts) > 2 else ""
            if pid not in pids and package not in line:
                continue
        lines.append(line)
    return lines


def main():
    # Windows consoles default to a legacy code page; UI texts contain symbols like "≥" and emoji.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--serial", required=True, help="device serial from `adb devices` (always required)")
    p.add_argument("--adb", help="path to adb")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("texts", help="list visible texts and content descriptions with their centers")
    t = sub.add_parser("tap", help="tap the element with this text or content description")
    t.add_argument("label")
    t.add_argument("--wait", type=float, default=2.0, help="seconds to wait after tapping (default 2)")
    t.add_argument("--shot", help="take a screenshot after the wait")
    w = sub.add_parser("wait", help="wait until a text appears")
    w.add_argument("label")
    w.add_argument("--timeout", type=float, default=10.0)
    s = sub.add_parser("shot", help="save a PNG screenshot")
    s.add_argument("path")
    ty = sub.add_parser("type", help="type text into the focused field (or tap --into first); non-ASCII: emulator only")
    ty.add_argument("text")
    ty.add_argument("--into", help="tap the element with this text or content description first")
    sc = sub.add_parser("scroll", help="swipe the screen; down reveals content below")
    sc.add_argument("direction", choices=["down", "up"])
    sc.add_argument("--times", type=int, default=1)
    st = sub.add_parser("scroll-to", help="scroll until a text appears, then print its position")
    st.add_argument("label")
    st.add_argument("--direction", choices=["down", "up"], default="down")
    st.add_argument("--max", type=int, default=10, help="most swipes before giving up (default 10)")
    k = sub.add_parser("key", help="press a key: back, home, enter, tab, delete, or a KEYCODE_ name or number")
    k.add_argument("name")
    c = sub.add_parser("crashes", help="print crash and R8-style error lines from logcat; exit 1 if any")
    c.add_argument("--package", help="only lines from this app's processes")
    sub.add_parser("clear-log", help="clear logcat")
    a = p.parse_args()

    dev = Device(find_adb(a.adb), a.serial)
    if a.cmd == "texts":
        for text, desc, x, y in dev.nodes():
            if text or desc:
                print(f"({x},{y})  {text!r}" + (f"  desc={desc!r}" if desc else ""))
    elif a.cmd == "tap":
        pos = dev.find(a.label)
        if not pos:
            sys.exit(f"not found: {a.label!r} (run `texts` to see what is on screen)")
        dev.run("shell", "input", "tap", str(pos[0]), str(pos[1]), check=True)
        print(f"tapped {a.label!r} at {pos}")
        time.sleep(a.wait)
        if a.shot:
            dev.screenshot(a.shot)
    elif a.cmd == "wait":
        end = time.time() + a.timeout
        while time.time() < end:
            if dev.find(a.label):
                print(f"found {a.label!r}")
                return
            time.sleep(0.5)
        sys.exit(f"timeout: {a.label!r} did not appear in {a.timeout}s")
    elif a.cmd == "type":
        if a.into:
            pos = dev.find(a.into)
            if not pos:
                sys.exit(f"not found: {a.into!r}")
            dev.run("shell", "input", "tap", str(pos[0]), str(pos[1]), check=True)
            time.sleep(0.5)
        dev.type_text(a.text)
        print(f"typed {a.text!r}")
    elif a.cmd == "scroll":
        for _ in range(a.times):
            dev.swipe(a.direction)
        print(f"scrolled {a.direction} x{a.times}")
    elif a.cmd == "scroll-to":
        for i in range(a.max + 1):
            pos = dev.find(a.label)
            if pos:
                print(f"found {a.label!r} at {pos} after {i} swipe(s)")
                return
            if i < a.max:
                dev.swipe(a.direction)
        sys.exit(f"not found after {a.max} swipes: {a.label!r}")
    elif a.cmd == "key":
        names = {"back": "KEYCODE_BACK", "home": "KEYCODE_HOME", "enter": "KEYCODE_ENTER", "tab": "KEYCODE_TAB",
                 "delete": "KEYCODE_DEL"}
        code = names.get(a.name.lower(), a.name)
        dev.run("shell", "input", "keyevent", code, check=True)
        print(f"pressed {code}")
    elif a.cmd == "shot":
        dev.screenshot(a.path)
    elif a.cmd == "crashes":
        lines = crash_lines(dev, a.package)
        print(f"crash/error lines: {len(lines)}")
        for line in lines[:40]:
            print(line)
        sys.exit(1 if lines else 0)
    elif a.cmd == "clear-log":
        dev.run("logcat", "-c", check=True)
        print("logcat cleared")


if __name__ == "__main__":
    main()
