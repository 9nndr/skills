#!/usr/bin/env python3
"""Audit AndroidManifest.xml for permissions and components that Google Play restricts.

Flags permissions that need a Play Console declaration form (SMS and Call Log, background
location, all files access, package visibility, install packages, photo and video access,
exact alarms, full-screen intents, foreground service types, accessibility, VPN, Health
Connect), plus permissions that must appear in the Data safety form. Each finding names the
policy, what Play asks for and the usual alternative.

Use the merged release manifest when you can: libraries add permissions you never typed.

Exit codes: 0 = nothing needs a declaration, 1 = declarations or removals needed, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

A = "{http://schemas.android.com/apk/res/android}"
T = "{http://schemas.android.com/tools}"

SMS_CALL = {
    "READ_SMS",
    "SEND_SMS",
    "WRITE_SMS",
    "RECEIVE_SMS",
    "RECEIVE_MMS",
    "RECEIVE_WAP_PUSH",
    "READ_CALL_LOG",
    "WRITE_CALL_LOG",
    "PROCESS_OUTGOING_CALLS",
}

RULES: dict[str, dict] = {
    **{
        p: {
            "severity": "high",
            "policy": "SMS and Call Log permissions",
            "ask": "Declaration Form; only for the default SMS/Phone/Assistant handler or listed exceptions",
            "alternative": "SMS Retriever / SMS User Consent API for OTP; intents to open the SMS or dialer app",
        }
        for p in SMS_CALL
    },
    "ACCESS_BACKGROUND_LOCATION": {
        "severity": "high",
        "policy": "Location permissions (background)",
        "ask": "declaration, a short video of the feature and an in-app prominent disclosure before the prompt",
        "alternative": "foreground-only location while the feature is visible, or a foreground service",
    },
    "MANAGE_EXTERNAL_STORAGE": {
        "severity": "high",
        "policy": "All files access",
        "ask": "declaration; only for file managers, backup, antivirus, document management and similar uses",
        "alternative": "Storage Access Framework, MediaStore, app-specific storage",
    },
    "QUERY_ALL_PACKAGES": {
        "severity": "high",
        "policy": "Package (app) visibility",
        "ask": "declaration; core purpose must need to see all installed apps",
        "alternative": "<queries> element listing the packages or intents you need",
    },
    "REQUEST_INSTALL_PACKAGES": {
        "severity": "high",
        "policy": "Request install packages",
        "ask": "declaration; core purpose must be installing other packages",
        "alternative": "remove; self-updates must go through Google Play (in-app updates API)",
    },
    "READ_MEDIA_IMAGES": {
        "severity": "medium",
        "policy": "Photo and video permissions",
        "ask": "declaration; only when broad photo access is core to the app (gallery, editor)",
        "alternative": "Android photo picker (no permission needed)",
    },
    "READ_MEDIA_VIDEO": {
        "severity": "medium",
        "policy": "Photo and video permissions",
        "ask": "declaration; only when broad video access is core to the app",
        "alternative": "Android photo picker (no permission needed)",
    },
    "USE_EXACT_ALARM": {
        "severity": "high",
        "policy": "Exact alarm permission",
        "ask": "allowed only for alarm clock, timer and calendar apps; declare the core use",
        "alternative": "SCHEDULE_EXACT_ALARM with a runtime check, or inexact alarms / WorkManager",
    },
    "SCHEDULE_EXACT_ALARM": {
        "severity": "low",
        "policy": "Exact alarm permission",
        "ask": "user grants it in settings on Android 14+; handle denial",
        "alternative": "inexact alarms or WorkManager if timing is flexible",
    },
    "USE_FULL_SCREEN_INTENT": {
        "severity": "medium",
        "policy": "Full-screen intent",
        "ask": "declaration; only calling and alarm apps keep it by default on Android 14+",
        "alternative": "high-priority notification without full-screen intent",
    },
    "BIND_ACCESSIBILITY_SERVICE": {
        "severity": "high",
        "policy": "AccessibilityService API",
        "ask": "declaration, prominent disclosure and consent; must help users with disabilities or be an allowed use",
        "alternative": "remove unless the app is an accessibility tool",
    },
    "BIND_VPN_SERVICE": {
        "severity": "high",
        "policy": "VpnService",
        "ask": "declaration; VPN must be core functionality; organization account usually expected",
        "alternative": "remove if VPN is not the core purpose",
    },
    "SYSTEM_ALERT_WINDOW": {
        "severity": "low",
        "policy": "Draw over other apps",
        "ask": "no form, but reviewers check the use; Android restricts it on Go devices",
        "alternative": "notifications or bubbles",
    },
    "BIND_DEVICE_ADMIN": {
        "severity": "high",
        "policy": "Device admin",
        "ask": "only for enterprise/device management with a clear disclosure",
        "alternative": "remove",
    },
    "READ_PHONE_STATE": {
        "severity": "low",
        "policy": "Data safety (device IDs)",
        "ask": "declare in Data safety if identifiers leave the device; often added by old SDKs",
        "alternative": 'remove with tools:node="remove" if not needed',
    },
    "READ_EXTERNAL_STORAGE": {
        "severity": "low",
        "policy": "Storage (legacy)",
        "ask": 'no effect on Android 13+; set android:maxSdkVersion="32"',
        "alternative": "READ_MEDIA_* or the photo picker",
    },
    "WRITE_EXTERNAL_STORAGE": {
        "severity": "low",
        "policy": "Storage (legacy)",
        "ask": 'no effect on Android 11+; set android:maxSdkVersion="28" or "29"',
        "alternative": "MediaStore or app-specific storage",
    },
}
DATA_SAFETY = {
    "ACCESS_FINE_LOCATION": "Precise location",
    "ACCESS_COARSE_LOCATION": "Approximate location",
    "CAMERA": "Photos and videos (if images leave the device)",
    "RECORD_AUDIO": "Audio",
    "READ_CONTACTS": "Contacts",
    "READ_CALENDAR": "Calendar",
    "GET_ACCOUNTS": "Personal info",
    "BODY_SENSORS": "Health and fitness",
    "ACTIVITY_RECOGNITION": "Health and fitness",
    "AD_ID": "Device or other IDs (advertising ID)",
    "READ_PHONE_NUMBERS": "Phone number",
    "POST_NOTIFICATIONS": None,
}


def short(name: str) -> str:
    for prefix in ("android.permission.", "com.google.android.gms.permission."):
        if name.startswith(prefix):
            return name[len(prefix) :]
    return name


def audit(xml_text: str) -> dict:
    root = ET.fromstring(xml_text)
    perms: dict[str, dict] = {}
    for tag in ("uses-permission", "uses-permission-sdk-23"):
        for el in root.iter(tag):
            name = el.get(A + "name", "")
            if not name:
                continue
            removed = el.get(T + "node") == "remove"
            perms[short(name)] = {"full_name": name, "removed": removed, "max_sdk": el.get(A + "maxSdkVersion")}
    findings = []
    for p, info in sorted(perms.items()):
        if info["removed"]:
            continue
        if p in RULES:
            rule = RULES[p]
            sev = rule["severity"]
            if p in ("READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE") and info["max_sdk"]:
                continue
            findings.append({"permission": p, **rule, "severity": sev})
        elif p.startswith("health."):
            findings.append(
                {
                    "permission": p,
                    "severity": "high",
                    "policy": "Health Connect",
                    "ask": "Health Connect declaration listing each data type and its use",
                    "alternative": "request only the data types you use",
                }
            )
        elif p.startswith("FOREGROUND_SERVICE_"):
            findings.append(
                {
                    "permission": p,
                    "severity": "medium",
                    "policy": "Foreground service types",
                    "ask": "Play Console foreground service declaration: type, user-visible use, video",
                    "alternative": "WorkManager or a user-initiated data transfer job",
                }
            )
    for svc in root.iter("service"):
        perm = short(svc.get(A + "permission", ""))
        if perm in ("BIND_ACCESSIBILITY_SERVICE", "BIND_VPN_SERVICE") and perm not in {
            f["permission"] for f in findings
        }:
            findings.append({"permission": perm, **RULES[perm], "component": svc.get(A + "name")})
        types = svc.get(A + "foregroundServiceType")
        if types:
            for t in types.split("|"):
                key = f"FOREGROUND_SERVICE_{t.upper()}"
                if key not in perms:
                    findings.append(
                        {
                            "permission": key,
                            "severity": "medium",
                            "policy": "Foreground service types",
                            "ask": f"service {svc.get(A + 'name')} declares type {t} but {key} is not requested",
                            "alternative": "add the matching permission or remove the type",
                        }
                    )
    data_safety = sorted({v for k, v in DATA_SAFETY.items() if k in perms and v and not perms[k]["removed"]})
    if any(k in SMS_CALL for k in perms if not perms[k]["removed"]):
        data_safety.append("SMS or MMS / Call history")
    order = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["permission"]))
    return {
        "permissions": sorted(p for p, i in perms.items() if not i["removed"]),
        "removed_with_tools_node": sorted(p for p, i in perms.items() if i["removed"]),
        "findings": findings,
        "data_safety_types": data_safety,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("manifest", help="AndroidManifest.xml (prefer the merged release manifest), or - for stdin")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--min-severity", choices=["low", "medium", "high"], default="low")
    args = p.parse_args(argv)
    try:
        text = sys.stdin.read() if args.manifest == "-" else Path(args.manifest).read_text(encoding="utf-8")
        r = audit(text)
    except (OSError, ET.ParseError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rank = {"low": 2, "medium": 1, "high": 0}
    r["findings"] = [f for f in r["findings"] if rank[f["severity"]] <= rank[args.min_severity]]
    if args.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{len(r['permissions'])} permission(s) requested")
        for f in r["findings"]:
            print(
                f"[{f['severity'].upper()}] {f['permission']} - {f['policy']}\n    Play asks: {f['ask']}\n"
                f"    Alternative: {f['alternative']}"
            )
        if r["data_safety_types"]:
            print("Declare in Data safety if the data leaves the device: " + ", ".join(r["data_safety_types"]))
        if not r["findings"]:
            print("OK: no permission needs a declaration form")
    needs = [f for f in r["findings"] if f["severity"] in ("high", "medium")]
    return 1 if needs else 0


if __name__ == "__main__":
    sys.exit(main())
