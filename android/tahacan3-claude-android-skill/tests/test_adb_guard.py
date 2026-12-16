"""Tests for hooks/adb_guard.py. Run: python -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
import adb_guard  # noqa: E402

PHONE_AND_EMU = "R58N123ABC,emulator-5554"
EMU_ONLY = "emulator-5554"


def decide(command, devices=PHONE_AND_EMU):
    os.environ["ADB_GUARD_DEVICES"] = devices
    r = adb_guard.decide(command)
    return r[0] if r else "allow"


class AdbGuard(unittest.TestCase):
    def test_read_only_and_server_commands_pass(self):
        for c in ["adb devices -l", "adb version", "adb kill-server", "adb connect 192.168.1.5:5555"]:
            self.assertEqual(decide(c), "allow", c)

    def test_device_command_without_serial_is_denied(self):
        for c in ["adb shell ls", "adb logcat -d", "adb install -r app.apk", '"$ADB" shell pm list packages']:
            self.assertEqual(decide(c), "deny", c)

    def test_serial_from_flags_or_env(self):
        self.assertEqual(decide("adb -s emulator-5554 shell ls"), "allow")
        self.assertEqual(decide("adb -e shell pm clear com.x"), "allow")
        self.assertEqual(decide("ANDROID_SERIAL=emulator-5554 adb shell pm clear com.x"), "allow")
        self.assertEqual(decide("$env:ANDROID_SERIAL='emulator-5554'; adb shell ls"), "allow")

    def test_destructive_on_emulator_passes(self):
        for c in ["adb -s emulator-5554 uninstall com.x", "adb -s emulator-5554 shell pm clear com.x",
                  "adb -s emulator-5554 shell settings put global animator_duration_scale 0"]:
            self.assertEqual(decide(c), "allow", c)

    def test_destructive_on_phone_is_denied(self):
        for c in ["adb -s R58N123ABC uninstall com.x",
                  "adb -s R58N123ABC shell pm clear com.x",
                  "adb -s R58N123ABC shell run-as com.x rm -rf databases",
                  "adb -s R58N123ABC shell settings put global auto_time 0",
                  "adb -d shell cmd package uninstall com.x",
                  'adb -s "$SERIAL" uninstall com.x',
                  "adb -s 192.168.1.5:5555 shell pm clear com.x",
                  'adb -s R58N123ABC shell "cd /sdcard; rm -rf x"']:
            self.assertEqual(decide(c), "deny", c)

    def test_read_only_on_phone_passes(self):
        for c in ["adb -s R58N123ABC logcat -d", "adb -s R58N123ABC shell date",
                  "adb -s R58N123ABC exec-out screencap -p"]:
            self.assertEqual(decide(c), "allow", c)

    def test_install_on_phone_asks_and_needs_r(self):
        self.assertEqual(decide("adb -s R58N123ABC install -r app.apk"), "ask")
        self.assertEqual(decide("adb -s R58N123ABC install app.apk"), "deny")
        self.assertEqual(decide("adb -s emulator-5554 install app.apk"), "allow")

    def test_adb_by_path(self):
        self.assertEqual(decide('"/c/Android/Sdk/platform-tools/adb.exe" -s R58N123ABC uninstall com.x'), "deny")
        self.assertEqual(decide(r'& "C:\Android\Sdk\platform-tools\adb.exe" -s R58N123ABC uninstall com.x'), "deny")

    def test_chained_commands_are_each_checked(self):
        self.assertEqual(decide("adb -s emulator-5554 shell ls && adb -s R58N123ABC uninstall com.x"), "deny")

    def test_gradle_device_tasks(self):
        self.assertEqual(decide("./gradlew :app:connectedDebugAndroidTest"), "deny")
        self.assertEqual(decide("./gradlew :app:connectedDebugAndroidTest", devices=EMU_ONLY), "allow")
        self.assertEqual(decide("ANDROID_SERIAL=emulator-5554 ./gradlew connectedCheck"), "allow")
        self.assertEqual(decide("./gradlew uninstallAll"), "deny")
        self.assertEqual(decide("./gradlew :app:testDebugUnitTest :app:lintDebug"), "allow")

    def test_unrelated_commands_pass(self):
        for c in ["git status", "ls -la", "echo adb uninstall", "python ui_drive.py --serial emulator-5554 texts"]:
            self.assertEqual(decide(c), "allow", c)

    def test_hook_protocol(self):
        event = json.dumps({"tool_name": "Bash", "tool_input": {"command": "adb -s R58N123ABC uninstall com.x"}})
        out = subprocess.run([sys.executable, os.path.join(HERE, "..", "hooks", "adb_guard.py")], input=event,
                             capture_output=True, text=True).stdout
        decision = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(decision["hookEventName"], "PreToolUse")
        self.assertEqual(decision["permissionDecision"], "deny")
        quiet = subprocess.run([sys.executable, os.path.join(HERE, "..", "hooks", "adb_guard.py")],
                               input=json.dumps({"tool_input": {"command": "git status"}}),
                               capture_output=True, text=True).stdout
        self.assertEqual(quiet, "")


if __name__ == "__main__":
    unittest.main()
