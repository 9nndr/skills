import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "play-data-safety", "data_safety_map.py"
ds = load_script(SKILL, SCRIPT)
APP = FIXTURES / "flutter-app"


def types(r):
    return {d["data_type"]: d for d in r["data_types"]}


def test_flutter_project_mapping():
    r = ds.scan(APP)
    assert {"Firebase Crashlytics", "Google AdMob", "Sign-in (Firebase Auth / Google)", "Location services"} <= set(
        r["sdks"]
    )
    t = types(r)
    assert "Advertising or marketing" in t["Device or other IDs"]["purposes"]
    assert "shared" in t["Device or other IDs"]["how"]
    assert "Crash logs" in t and "Email address" in t
    assert "permission ACCESS_COARSE_LOCATION" in t["Approximate location"]["sources"]
    assert r["permissions"] == ["ACCESS_COARSE_LOCATION", "CAMERA"]


def test_gaps():
    r = ds.scan(APP)
    gaps = " ".join(r["gaps"])
    assert r["accounts_detected"] and not r["account_deletion_detected"]
    assert "account deletion" in gaps and "AD_ID" in gaps
    assert r["unknown_dependencies"] == ["com.example.vendor:mystery-sdk"]


def test_deletion_found(tmp_path):
    (tmp_path / "pubspec.yaml").write_text("dependencies:\n  firebase_auth: ^5.0.0\n")
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / "settings.dart").write_text("Future<void> deleteAccount() async {}\n")
    r = ds.scan(tmp_path)
    assert r["account_deletion_detected"] and r["gaps"] == []


def test_single_manifest_file():
    r = ds.scan(FIXTURES / "AndroidManifest.xml")
    t = types(r)
    assert "Precise location" in t and "Device or other IDs (advertising ID)" in t


def test_cli():
    r = run_script(SKILL, SCRIPT, str(APP))
    assert r.returncode == 1 and "| Device or other IDs |" in r.stdout and "Gaps:" in r.stdout
    r = run_script(SKILL, SCRIPT, str(APP), "--json")
    assert json.loads(r.stdout)["accounts_detected"] is True
    assert run_script(SKILL, SCRIPT, "no/such/dir").returncode == 2
