"""PreToolUse guard for shell commands: keeps adb and Gradle device tasks away from the user's real phone.

Reads the hook event (JSON) on stdin and prints a decision only when it has an objection:

- deny  an adb command that acts on a device without naming one (-s <serial>, -e, or ANDROID_SERIAL)
- deny  a data-destroying adb command (uninstall, pm clear, rm, settings put, date, ...) on a device that is not an
        emulator, or whose serial is not written out
- ask   an install on a device that is not an emulator, so the user confirms it
- deny  Gradle tasks that install and uninstall on every connected device (connected*AndroidTest, connectedCheck,
        uninstall*) while a real phone is connected and ANDROID_SERIAL does not point at an emulator

Everything else passes silently. The guard reads command text, so it can miss a command built at run time (a variable
holding "uninstall", a script file); the skill's written rules still apply.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys

# adb commands that only read state or manage the server; they need no device.
NO_DEVICE = {"devices", "version", "help", "start-server", "kill-server", "connect", "disconnect", "pair", "mdns",
             "keygen", "reconnect", "host-features"}
# adb subcommands and shell commands that delete data or change device settings.
DESTRUCTIVE_ADB = {"uninstall", "root", "unroot", "disable-verity", "remount", "sideload"}
DESTRUCTIVE_SHELL = [
    r"\bpm\s+(clear|uninstall|reset-permissions)\b",
    r"\bcmd\s+package\s+(clear|uninstall)\b",
    r"(^|[\s;&|'\"])rm\s",
    r"\bsettings\s+(put|delete|reset)\b",
    r"(^|[\s;&|'\"])date\s+(-s|@?\d)",
    r"\bsvc\s+(wifi|data|bluetooth|power)\b",
    r"\bwipe\b",
    r"\brecovery\b",
]
GRADLE_DEVICE_TASK = re.compile(r"(^|[\s:])(connected\w*AndroidTest|connectedCheck|uninstall\w*)\b")
WRAPPERS = {"sudo", "exec", "command", "nohup", "env", "time", "timeout", "call", "&", "xargs"}
EMULATOR = re.compile(r"^emulator-\d+$")
ENV_SERIAL = re.compile(r"ANDROID_SERIAL\s*=\s*['\"]?([\w.:\-]+)")


def split_commands(command):
    """Token lists of the simple commands in a shell line, split on ; & | and newlines outside quotes."""
    # Backslashes in Windows paths would be read as escapes; adb flags and serials never contain them.
    text = command.replace("\\", "/").replace("\n", " ; ")
    lex = shlex.shlex(text, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    try:
        toks = list(lex)
    except ValueError:
        toks = text.split()
    out, cur = [], []
    for t in toks:
        if t and set(t) <= set(";&|"):
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        out.append(cur)
    return out


def is_adb(tok):
    base = re.split(r"[\\/]", tok)[-1].lower()
    return base in ("adb", "adb.exe") or tok in ("$ADB", "${ADB}", "$ADB_NATIVE", "${ADB_NATIVE}") or \
        tok.startswith(("$ADB", "${ADB"))


def env_serial(command):
    m = ENV_SERIAL.search(command)
    return m.group(1) if m else None


def connected_devices():
    """Serials from `adb devices`, or None when adb is unavailable. ADB_GUARD_DEVICES overrides it for tests."""
    fake = os.environ.get("ADB_GUARD_DEVICES")
    if fake is not None:
        return [d for d in fake.split(",") if d]
    adb = shutil.which("adb")
    for home in (os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT")):
        if not adb and home:
            for name in ("adb", "adb.exe"):
                cand = os.path.join(home, "platform-tools", name)
                if os.path.isfile(cand):
                    adb = cand
    if not adb:
        return None
    try:
        out = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return [line.split()[0] for line in out.splitlines()[1:] if line.strip() and len(line.split()) > 1]


def check_adb(args, command):
    """args: the tokens after `adb`. Returns (decision, reason) or None."""
    serial, i, target = None, 0, None
    while i < len(args) and args[i].startswith("-"):
        flag = args[i]
        if flag == "-s" and i + 1 < len(args):
            serial = args[i + 1]; i += 2; continue
        if flag in ("-e", "-d", "-t"):
            target = flag
            if flag == "-t":
                i += 1
        if flag in ("-H", "-P", "-L") and i + 1 < len(args):
            i += 1
        i += 1
    rest = args[i:]
    if not rest:
        return None
    sub = rest[0]
    if sub in NO_DEVICE:
        return None
    if serial is None and target is None:
        serial = env_serial(command)
        if serial is None:
            return ("deny", "adb acts on a device here without naming one. Add -s <serial> (see `adb devices`); with a "
                            "phone and an emulator connected, a bare adb can hit the phone.")
    if target == "-e":
        serial = "emulator-0"
    known = serial is not None and not serial.startswith("$")
    on_emulator = known and EMULATOR.match(serial) is not None

    shell_text = " ".join(rest[1:]) if sub in ("shell", "exec-out") else ""
    destructive = sub in DESTRUCTIVE_ADB or any(re.search(p, shell_text) for p in DESTRUCTIVE_SHELL)
    if destructive and not on_emulator:
        where = f"device {serial}" if known else "a device whose serial is not written out"
        return ("deny", f"Refused: this adb command deletes data or changes settings on {where}, which may be the "
                        "user's real phone. Run it only on an emulator (adb -s emulator-NNNN). If the user really "
                        "wants this on their phone, they should run it themselves.")
    if sub in ("install", "install-multiple") and not on_emulator:
        if "-r" not in rest:
            return ("deny", "Installing on a real phone needs -r (adb install -r) so the user's data is kept.")
        return ("ask", f"Install on {serial if known else 'a device that may be a real phone'}: confirm with the user "
                       "first, and make sure the APK has the installed app's signature.")
    return None


def check_gradle(segment, command):
    if not GRADLE_DEVICE_TASK.search(segment):
        return None
    serial = env_serial(command)
    if serial and EMULATOR.match(serial):
        return None
    devices = connected_devices()
    if devices is not None and all(EMULATOR.match(d) for d in devices):
        return None
    return ("deny", "This Gradle task installs and then uninstalls the app on every connected device, which deletes "
                    "its data. Set ANDROID_SERIAL=emulator-NNNN for the command (or unplug the phone) and retry.")


def decide(command):
    worst = None
    for toks in split_commands(command):
        seg = " ".join(toks)
        # Skip leading VAR=value assignments.
        while toks and re.match(r"^\w+=", toks[0]):
            toks = toks[1:]
        # Skip wrappers so `timeout 30 adb ...` is seen; `echo adb uninstall` is not an adb call.
        while toks and (toks[0] in WRAPPERS or re.match(r"^\d+[smh]?$", toks[0])):
            toks = toks[1:]
        result = check_adb(toks[1:], command) if toks and is_adb(toks[0]) else None
        if result is None and re.search(r"gradlew|gradle(\.bat)?\b", seg):
            result = check_gradle(seg, command)
        if result and (worst is None or (result[0] == "deny" and worst[0] != "deny")):
            worst = result
    return worst


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command = (event.get("tool_input") or {}).get("command") or ""
    if not command:
        return 0
    result = decide(command)
    if result:
        decision, reason = result
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                                 "permissionDecisionReason": f"[android skill] {reason}"}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
