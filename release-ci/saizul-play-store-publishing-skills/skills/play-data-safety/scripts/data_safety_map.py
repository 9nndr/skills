#!/usr/bin/env python3
"""Draft Google Play Data safety answers from an Android or Flutter project.

Scans Gradle build files (build.gradle, build.gradle.kts, libs.versions.toml), Flutter
pubspec.yaml and AndroidManifest.xml for well-known SDKs and permissions, and maps each to the
Data safety data types it usually collects or shares, with purposes. The result is a starting
point: confirm every row against each SDK's own Data safety guidance and your app's real
behaviour.

Exit codes: 0 = mapped, 1 = mapped with gaps to resolve (unknown SDKs or missing account
deletion/privacy policy evidence), 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# pattern -> (sdk label, [(data type, collected/shared, purposes)])
SDKS: list[tuple[str, str, list[tuple[str, str, str]]]] = [
    (
        r"firebase[-_]analytics|firebase_analytics",
        "Firebase / Google Analytics",
        [
            ("App interactions", "collected", "Analytics"),
            ("Device or other IDs", "collected", "Analytics"),
            ("Approximate location", "collected", "Analytics (derived from IP)"),
        ],
    ),
    (
        r"firebase[-_]crashlytics|firebase_crashlytics",
        "Firebase Crashlytics",
        [
            ("Crash logs", "collected", "App functionality, Analytics"),
            ("Diagnostics", "collected", "App functionality, Analytics"),
            ("Device or other IDs", "collected", "App functionality"),
        ],
    ),
    (
        r"firebase[-_]messaging|firebase_messaging|onesignal",
        "Push messaging (FCM / OneSignal)",
        [
            ("Device or other IDs", "collected", "App functionality (push token)"),
        ],
    ),
    (
        r"firebase[-_]auth|firebase_auth|play-services-auth|google_sign_in|credentials",
        "Sign-in (Firebase Auth / Google)",
        [
            ("Email address", "collected", "Account management, App functionality"),
            ("Name", "collected", "Account management"),
            ("User IDs", "collected", "Account management"),
        ],
    ),
    (
        r"firebase[-_]firestore|cloud_firestore|firebase[-_]database|firebase_database|supabase",
        "Cloud database",
        [
            ("(data your app stores)", "collected", "App functionality - list each type you save"),
        ],
    ),
    (
        r"firebase[-_]storage|firebase_storage",
        "Firebase Storage",
        [
            ("Photos or Files and docs (whatever users upload)", "collected", "App functionality"),
        ],
    ),
    (
        r"play-services-ads|google_mobile_ads|com\.google\.android\.gms:play-services-ads",
        "Google AdMob",
        [
            ("Device or other IDs", "collected and shared", "Advertising or marketing, Analytics, Fraud prevention"),
            ("App interactions", "collected and shared", "Advertising or marketing, Analytics"),
            ("Approximate location", "collected and shared", "Advertising or marketing"),
            ("Diagnostics", "collected", "Analytics"),
        ],
    ),
    (
        r"facebook-android-sdk|facebook-core|facebook-login|facebook_app_events|flutter_facebook_auth|audience-network",
        "Meta (Facebook) SDK",
        [
            ("Device or other IDs", "collected and shared", "Analytics, Advertising or marketing"),
            ("App interactions", "collected and shared", "Analytics, Advertising or marketing"),
        ],
    ),
    (
        r"appsflyer|adjust|branch|singular",
        "Attribution SDK",
        [
            ("Device or other IDs", "collected and shared", "Analytics, Advertising or marketing"),
            ("App interactions", "collected and shared", "Analytics"),
        ],
    ),
    (
        r"mixpanel|amplitude|posthog|segment|clevertap|moengage",
        "Product analytics SDK",
        [
            ("App interactions", "collected", "Analytics"),
            ("Device or other IDs", "collected", "Analytics"),
        ],
    ),
    (
        r"sentry|bugsnag|instabug",
        "Crash reporting SDK",
        [
            ("Crash logs", "collected", "App functionality, Analytics"),
            ("Diagnostics", "collected", "App functionality"),
        ],
    ),
    (
        r"billingclient|billing-ktx|in_app_purchase|revenuecat|purchases_flutter",
        "Google Play Billing / IAP",
        [
            ("Purchase history", "collected", "App functionality"),
        ],
    ),
    (
        r"play-services-location|geolocator|location:",
        "Location services",
        [
            ("Approximate location", "collected", "App functionality"),
            ("Precise location", "collected", "App functionality (only if fine location is requested)"),
        ],
    ),
    (
        r"play-services-maps|google_maps_flutter|mapbox",
        "Maps SDK",
        [
            ("(check) location shown on map", "maybe", "Only if you send the user's location anywhere"),
        ],
    ),
    (
        r"sslcommerz|bkash|nagad|stripe|razorpay|paypal",
        "Payment gateway SDK",
        [
            ("Purchase history", "collected", "App functionality"),
            (
                "(check) Financial info handled by the gateway",
                "shared",
                "App functionality - read the gateway's disclosure",
            ),
        ],
    ),
    (
        r"tawk|intercom|zendesk|freshchat|crisp",
        "Support chat SDK",
        [
            ("Other in-app messages", "collected and shared", "App functionality, Customer support"),
            ("Email address / Name", "collected", "Customer support"),
        ],
    ),
]

PERMISSIONS: dict[str, tuple[str, str]] = {
    "ACCESS_FINE_LOCATION": ("Precise location", "App functionality"),
    "ACCESS_COARSE_LOCATION": ("Approximate location", "App functionality"),
    "ACCESS_BACKGROUND_LOCATION": ("Precise location (background)", "App functionality"),
    "READ_CONTACTS": ("Contacts", "App functionality"),
    "CAMERA": ("Photos / Videos (if captured images leave the device)", "App functionality"),
    "RECORD_AUDIO": ("Voice or sound recordings (if audio leaves the device)", "App functionality"),
    "READ_MEDIA_IMAGES": ("Photos", "App functionality"),
    "READ_MEDIA_VIDEO": ("Videos", "App functionality"),
    "READ_MEDIA_AUDIO": ("Music files / Other audio files", "App functionality"),
    "READ_CALENDAR": ("Calendar events", "App functionality"),
    "READ_SMS": ("SMS or MMS", "App functionality"),
    "RECEIVE_SMS": ("SMS or MMS", "App functionality"),
    "READ_CALL_LOG": ("Calls (call history)", "App functionality"),
    "READ_PHONE_NUMBERS": ("Phone number", "App functionality"),
    "GET_ACCOUNTS": ("Email address / User IDs", "Account management"),
    "BODY_SENSORS": ("Health info", "App functionality"),
    "ACTIVITY_RECOGNITION": ("Fitness info", "App functionality"),
    "AD_ID": ("Device or other IDs (advertising ID)", "Advertising or marketing / Analytics"),
}

IGNORED_PREFIXES = (
    "androidx.",
    "org.jetbrains",
    "com.android.tools",
    "junit",
    "org.junit",
    "com.google.android.material",
    "com.google.firebase:firebase-bom",
    "org.robolectric",
    "io.mockk",
    "org.mockito",
)
BUILD_FILES = ("build.gradle", "build.gradle.kts", "libs.versions.toml", "pubspec.yaml")
DELETION_HINTS = re.compile(r"delete[_ ]?account|deleteAccount|account[_ ]deletion|অ্যাকাউন্ট মুছ", re.I)
SIGNUP_HINTS = re.compile(r"createUserWith|sign[_ ]?up|register|signUp|firebase[-_]auth|firebase_auth", re.I)


def summarise_how(hows: set[str]) -> str:
    if any("shared" in h for h in hows):
        return "collected and shared"
    if hows == {"maybe"}:
        return "check"
    if all("if sent off device" in h for h in hows):
        return "collected (if sent off device)"
    return "collected"


def find_files(root: Path) -> tuple[list[Path], list[Path], list[Path]]:
    skip = {"build", ".gradle", ".dart_tool", "node_modules", ".git", "Pods", ".idea"}
    builds, manifests, sources = [], [], []
    for p in root.rglob("*"):
        if any(part in skip for part in p.parts) or not p.is_file():
            continue
        if p.name in BUILD_FILES:
            builds.append(p)
        elif p.name == "AndroidManifest.xml":
            manifests.append(p)
        elif p.suffix in (".kt", ".java", ".dart"):
            sources.append(p)
    return sorted(builds), sorted(manifests), sorted(sources)


def scan(root: Path) -> dict:
    if root.is_file():
        builds = [root] if root.name in BUILD_FILES else []
        manifests = [root] if root.name == "AndroidManifest.xml" else []
        sources: list[Path] = []
    else:
        builds, manifests, sources = find_files(root)
    build_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in builds)
    rows: dict[str, dict] = {}
    sdks_found = []

    def add(dtype, how, purpose, source):
        row = rows.setdefault(dtype, {"data_type": dtype, "how": set(), "purposes": set(), "sources": set()})
        row["how"].add(how)
        row["purposes"].update(x.strip() for x in purpose.split(","))
        row["sources"].add(source)

    for pattern, label, types in SDKS:
        if re.search(pattern, build_text, re.I):
            sdks_found.append(label)
            for dtype, how, purpose in types:
                add(dtype, how, purpose, label)
    deps = set(re.findall(r"['\"]([a-z0-9_.-]+:[a-z0-9_.-]+)(?::[^'\"]*)?['\"]", build_text, re.I))
    unknown = sorted(
        d for d in deps if not any(re.search(pat, d, re.I) for pat, _, _ in SDKS) and not d.startswith(IGNORED_PREFIXES)
    )
    perms = set()
    for m in manifests:
        perms.update(
            re.findall(
                r"android:name=\"(?:android\.permission\.|com\.google\.android\.gms\.permission\.)"
                r"([A-Z_]+)\"",
                m.read_text(encoding="utf-8", errors="replace"),
            )
        )
    for perm in sorted(perms):
        if perm in PERMISSIONS:
            dtype, purpose = PERMISSIONS[perm]
            add(dtype, "collected (if sent off device)", purpose, f"permission {perm}")
    src_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sources[:3000])
    has_accounts = bool(SIGNUP_HINTS.search(src_text) or SIGNUP_HINTS.search(build_text))
    has_deletion = bool(DELETION_HINTS.search(src_text))
    gaps = []
    if has_accounts and not has_deletion:
        gaps.append(
            "app appears to create accounts but no in-app account deletion code was found; Play requires "
            "in-app deletion and a web deletion link"
        )
    if "Google AdMob" in sdks_found and "AD_ID" not in perms:
        gaps.append(
            "ads SDK found but com.google.android.gms.permission.AD_ID not declared in the scanned manifest "
            "(merged manifest may add it; check)"
        )
    if unknown:
        gaps.append(f"{len(unknown)} dependency(ies) not in the SDK map; check each one's data practices")
    return {
        "scanned": {
            "build_files": [str(p) for p in builds],
            "manifests": [str(p) for p in manifests],
            "source_files": len(sources),
        },
        "sdks": sdks_found,
        "permissions": sorted(perms),
        "data_types": [
            {
                "data_type": r["data_type"],
                "how": summarise_how(r["how"]),
                "purposes": sorted(r["purposes"]),
                "sources": sorted(r["sources"]),
            }
            for r in sorted(rows.values(), key=lambda r: r["data_type"])
        ],
        "unknown_dependencies": unknown,
        "accounts_detected": has_accounts,
        "account_deletion_detected": has_deletion,
        "gaps": gaps,
    }


def render(r: dict) -> str:
    out = [
        f"SDKs: {', '.join(r['sdks']) or 'none recognised'}",
        f"Permissions: {', '.join(r['permissions']) or 'none found'}",
        "",
        "| Data type | Collected / shared | Purposes | From |",
        "| --- | --- | --- | --- |",
    ]
    for d in r["data_types"]:
        out.append(f"| {d['data_type']} | {d['how']} | {', '.join(d['purposes'])} | {', '.join(d['sources'])} |")
    if r["unknown_dependencies"]:
        out += ["", "Check these dependencies yourself:"] + [f"- {u}" for u in r["unknown_dependencies"]]
    if r["gaps"]:
        out += ["", "Gaps:"] + [f"- {g}" for g in r["gaps"]]
    out += ["", "Draft only: confirm against each SDK's Data safety guidance and the app's real behaviour."]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="project folder, or a single build.gradle / pubspec.yaml / AndroidManifest.xml")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    root = Path(args.path)
    if not root.exists():
        print(f"error: {root} not found", file=sys.stderr)
        return 2
    r = scan(root)
    print(json.dumps(r, indent=2, ensure_ascii=False) if args.json else render(r))
    return 1 if r["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
