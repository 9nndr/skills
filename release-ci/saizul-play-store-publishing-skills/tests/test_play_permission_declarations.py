import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "play-permission-declarations", "permission_audit.py"
pa = load_script(SKILL, SCRIPT)


def audit(name="AndroidManifest.xml"):
    return pa.audit((FIXTURES / name).read_text())


def test_restricted_permissions_found():
    r = audit()
    found = {f["permission"]: f for f in r["findings"]}
    assert found["ACCESS_BACKGROUND_LOCATION"]["severity"] == "high"
    assert found["READ_SMS"]["policy"] == "SMS and Call Log permissions"
    assert found["READ_MEDIA_IMAGES"]["severity"] == "medium"
    assert "photo picker" in found["READ_MEDIA_IMAGES"]["alternative"]
    assert found["health.READ_STEPS"]["policy"] == "Health Connect"
    assert found["FOREGROUND_SERVICE_LOCATION"]["policy"] == "Foreground service types"
    assert "FOREGROUND_SERVICE_DATASYNC" in found
    assert found["BIND_ACCESSIBILITY_SERVICE"]["component"] == ".HelperService"
    assert r["findings"][0]["severity"] == "high"


def test_removed_and_maxsdk_respected():
    r = audit()
    found = {f["permission"] for f in r["findings"]}
    assert "QUERY_ALL_PACKAGES" not in found and r["removed_with_tools_node"] == ["QUERY_ALL_PACKAGES"]
    assert "READ_EXTERNAL_STORAGE" not in found
    assert "WRITE_EXTERNAL_STORAGE" in found


def test_data_safety_types():
    r = audit()
    assert "Precise location" in r["data_safety_types"]
    assert "Device or other IDs (advertising ID)" in r["data_safety_types"]
    assert "SMS or MMS / Call history" in r["data_safety_types"]


def test_clean_manifest():
    r = audit("AndroidManifest-clean.xml")
    assert r["findings"] == [] and r["permissions"] == ["INTERNET", "POST_NOTIFICATIONS"]


def test_cli():
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "AndroidManifest.xml"))
    assert r.returncode == 1 and "[HIGH] ACCESS_BACKGROUND_LOCATION" in r.stdout
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "AndroidManifest.xml"), "--min-severity", "high", "--json")
    assert all(f["severity"] == "high" for f in json.loads(r.stdout)["findings"])
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "AndroidManifest-clean.xml"))
    assert r.returncode == 0 and "OK" in r.stdout
    assert run_script(SKILL, SCRIPT, "-", stdin="<not xml").returncode == 2
