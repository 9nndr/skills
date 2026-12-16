#!/usr/bin/env python3
r"""Upload and promote Android App Bundles on Google Play (Publishing API v3).

Dependencies:

    pip install google-auth requests

Endpoints, paths and the OAuth scope are taken from the live androidpublisher:v3
discovery document (revision 20260805).

Examples:

    # prove auth and app-level authorisation work (inserts then deletes an edit)
    ./upload_aab.py whoami --package com.example.app --key play-store-key.json

    # upload a bundle + mapping + native symbols to internal testing
    ./upload_aab.py upload \
        --package com.example.app --key play-store-key.json \
        --aab app/build/outputs/bundle/release/app-release.aab \
        --mapping app/build/outputs/mapping/release/mapping.txt \
        --native-symbols native-debug-symbols.zip \
        --track internal --status completed \
        --release-notes en-US="Bug fixes." \
        --retain 141 --retain 142

    # dry run: everything except the commit
    ./upload_aab.py upload ... --validate-only

    # promote an existing version code to a 10% production rollout
    ./upload_aab.py promote --package com.example.app --key play-store-key.json \
        --version-code 143 --track production --status inProgress --user-fraction 0.1

    # widen the rollout, then finish it
    ./upload_aab.py rollout --package com.example.app --key play-store-key.json \
        --version-code 143 --track production --user-fraction 0.5
    ./upload_aab.py rollout --package com.example.app --key play-store-key.json \
        --version-code 143 --track production --complete

    # stop serving a bad release to new users
    ./upload_aab.py halt --package com.example.app --key play-store-key.json \
        --version-code 143 --track production
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any, Dict, List, Optional

try:
    import requests
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
except ImportError:  # pragma: no cover
    sys.exit("Missing dependencies. Run: pip install google-auth requests")

SCOPE = "https://www.googleapis.com/auth/androidpublisher"
HOST = "https://androidpublisher.googleapis.com"
BASE = f"{HOST}/androidpublisher/v3/applications"
UPLOAD = f"{HOST}/upload/androidpublisher/v3/applications"

VALID_STATUSES = ("draft", "inProgress", "halted", "completed")


# --------------------------------------------------------------------------- auth


def make_session(key_path: Optional[str]) -> AuthorizedSession:
    """Build an authorised session from a service-account JSON key.

    Falls back to GOOGLE_APPLICATION_CREDENTIALS, then to
    SERVICE_ACCOUNT_JSON holding the raw JSON body (handy in CI, where
    writing the key to disk is undesirable).
    """
    raw = os.environ.get("SERVICE_ACCOUNT_JSON")
    if key_path:
        creds = service_account.Credentials.from_service_account_file(
            key_path, scopes=[SCOPE]
        )
    elif raw:
        import json

        creds = service_account.Credentials.from_service_account_info(
            json.loads(raw), scopes=[SCOPE]
        )
    elif os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        creds = service_account.Credentials.from_service_account_file(
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"], scopes=[SCOPE]
        )
    else:
        sys.exit("No credentials. Pass --key, or set SERVICE_ACCOUNT_JSON.")
    return AuthorizedSession(creds)


def check(resp: requests.Response, what: str) -> Dict[str, Any]:
    if not resp.ok:
        sys.stderr.write(f"\n{what} failed: HTTP {resp.status_code}\n{resp.text}\n")
        raise SystemExit(1)
    return resp.json() if resp.content else {}


# ---------------------------------------------------------------------- edit verbs


def insert_edit(s: AuthorizedSession, pkg: str) -> str:
    r = s.post(f"{BASE}/{pkg}/edits", headers={"Content-Length": "0"})
    edit = check(r, "edits.insert")
    print(f"edit inserted: {edit['id']}")
    return edit["id"]


def delete_edit(s: AuthorizedSession, pkg: str, edit_id: str) -> None:
    s.delete(f"{BASE}/{pkg}/edits/{edit_id}")


def upload_bundle(s: AuthorizedSession, pkg: str, edit_id: str, aab: str) -> int:
    size = os.path.getsize(aab)
    print(f"uploading {aab} ({size / 1e6:.1f} MB) ...")
    with open(aab, "rb") as fh:
        r = s.post(
            f"{UPLOAD}/{pkg}/edits/{edit_id}/bundles",
            params={"uploadType": "media"},
            headers={"Content-Type": "application/octet-stream"},
            data=fh,
        )
    bundle = check(r, "edits.bundles.upload")
    print(f"uploaded versionCode {bundle['versionCode']}")
    return int(bundle["versionCode"])


def upload_deobfuscation(
    s: AuthorizedSession, pkg: str, edit_id: str, code: int, path: str, kind: str
) -> None:
    """kind is 'proguard' (mapping.txt) or 'nativeCode' (zip of unstripped .so)."""
    print(f"uploading {kind} file {path} for versionCode {code} ...")
    with open(path, "rb") as fh:
        r = s.post(
            f"{UPLOAD}/{pkg}/edits/{edit_id}/apks/{code}/deobfuscationFiles/{kind}",
            params={"uploadType": "media"},
            headers={"Content-Type": "application/octet-stream"},
            data=fh,
        )
    check(r, f"edits.deobfuscationfiles.upload ({kind})")


def existing_version_codes(
    s: AuthorizedSession, pkg: str, edit_id: str, track: str
) -> List[int]:
    """Version codes currently on a track — pass these to --retain so a track
    write does not de-list older releases."""
    r = s.get(f"{BASE}/{pkg}/edits/{edit_id}/tracks/{track}")
    if r.status_code == 404:
        return []
    data = check(r, f"edits.tracks.get ({track})")
    return [
        int(c)
        for rel in data.get("releases", [])
        for c in rel.get("versionCodes", [])
    ]


def update_track(
    s: AuthorizedSession, pkg: str, edit_id: str, track: str, release: Dict[str, Any]
) -> None:
    r = s.put(
        f"{BASE}/{pkg}/edits/{edit_id}/tracks/{track}",
        json={"track": track, "releases": [release]},
    )
    check(r, f"edits.tracks.update ({track})")
    frac = release.get("userFraction")
    suffix = f" at {frac:.0%}" if frac else ""
    print(f"track {track} set to {release['status']}{suffix}")


def validate_edit(s: AuthorizedSession, pkg: str, edit_id: str) -> None:
    r = s.post(f"{BASE}/{pkg}/edits/{edit_id}:validate", headers={"Content-Length": "0"})
    check(r, "edits.validate")
    print("edit validated")


def commit_edit(
    s: AuthorizedSession, pkg: str, edit_id: str, changes_not_sent_for_review: bool
) -> None:
    params = {}
    if changes_not_sent_for_review:
        params["changesNotSentForReview"] = "true"
    r = s.post(
        f"{BASE}/{pkg}/edits/{edit_id}:commit",
        params=params,
        headers={"Content-Length": "0"},
    )
    check(r, "edits.commit")
    print(f"edit {edit_id} committed")


# ------------------------------------------------------------------ release builder


def build_release(args, version_codes: List[int]) -> Dict[str, Any]:
    release: Dict[str, Any] = {
        "status": args.status,
        # int64 fields are strings on the wire; must list every code to RETAIN,
        # not just the new one, or older releases are de-listed.
        "versionCodes": [str(c) for c in version_codes],
    }
    if args.release_name:
        release["name"] = args.release_name
    if getattr(args, "user_fraction", None) is not None:
        release["userFraction"] = args.user_fraction
    if getattr(args, "in_app_update_priority", None) is not None:
        # 0-5, 5 highest. Cannot be changed once the release is rolled out.
        release["inAppUpdatePriority"] = args.in_app_update_priority
    if getattr(args, "country", None):
        # Only allowed for inProgress releases on the production track.
        release["countryTargeting"] = {
            "countries": args.country,
            "includeRestOfWorld": args.include_rest_of_world,
        }
    notes = []
    for pair in getattr(args, "release_notes", None) or []:
        lang, _, text = pair.partition("=")
        if not text:
            sys.exit(f"--release-notes expects LOCALE=TEXT, got: {pair}")
        notes.append({"language": lang, "text": text})
    for path in getattr(args, "release_notes_file", None) or []:
        lang, _, fp = path.partition("=")
        if not fp:
            sys.exit(f"--release-notes-file expects LOCALE=PATH, got: {path}")
        with open(fp, encoding="utf-8") as fh:
            notes.append({"language": lang, "text": fh.read().strip()})
    if notes:
        release["releaseNotes"] = notes
    return release


def validate_release_args(args) -> None:
    if args.status not in VALID_STATUSES:
        sys.exit(f"--status must be one of {', '.join(VALID_STATUSES)}")
    frac = getattr(args, "user_fraction", None)
    if frac is not None:
        if not 0 < frac < 1:
            sys.exit("--user-fraction must satisfy 0 < fraction < 1 (0.1 means 10%)")
        if args.status not in ("inProgress", "halted"):
            sys.exit("--user-fraction is only settable when status is inProgress or halted")
    if args.status == "inProgress" and frac is None:
        sys.exit("status inProgress requires --user-fraction")
    if getattr(args, "country", None) and args.status != "inProgress":
        sys.exit("countryTargeting is only allowed for inProgress production releases")


# ----------------------------------------------------------------------- subcommands


def retained(s: AuthorizedSession, args, edit_id: str) -> List[int]:
    codes = list(args.retain)
    if args.retain_existing:
        codes += existing_version_codes(s, args.package, edit_id, args.track)
    return codes


def cmd_whoami(args) -> None:
    s = make_session(args.key)
    edit_id = insert_edit(s, args.package)
    delete_edit(s, args.package, edit_id)
    print(f"OK — authenticated and authorised for {args.package}")


def cmd_upload(args) -> None:
    validate_release_args(args)
    s = make_session(args.key)
    edit_id = insert_edit(s, args.package)
    try:
        code = upload_bundle(s, args.package, edit_id, args.aab)
        if args.mapping:
            upload_deobfuscation(s, args.package, edit_id, code, args.mapping, "proguard")
        if args.native_symbols:
            upload_deobfuscation(
                s, args.package, edit_id, code, args.native_symbols, "nativeCode"
            )
        codes = sorted({code, *retained(s, args, edit_id)})
        update_track(s, args.package, edit_id, args.track, build_release(args, codes))
        validate_edit(s, args.package, edit_id)
        if args.validate_only:
            delete_edit(s, args.package, edit_id)
            print("validate-only: edit discarded, nothing published")
            return
        commit_edit(s, args.package, edit_id, args.changes_not_sent_for_review)
        print(f"\ndone: versionCode {code} on track {args.track} ({args.status})")
    except BaseException:
        delete_edit(s, args.package, edit_id)
        raise


def cmd_promote(args) -> None:
    """Move an already-uploaded versionCode onto another track. No re-upload."""
    validate_release_args(args)
    s = make_session(args.key)
    edit_id = insert_edit(s, args.package)
    try:
        codes = sorted({args.version_code, *retained(s, args, edit_id)})
        update_track(s, args.package, edit_id, args.track, build_release(args, codes))
        validate_edit(s, args.package, edit_id)
        if args.validate_only:
            delete_edit(s, args.package, edit_id)
            print("validate-only: edit discarded, nothing published")
            return
        commit_edit(s, args.package, edit_id, args.changes_not_sent_for_review)
        print(f"\ndone: versionCode {args.version_code} promoted to {args.track}")
    except BaseException:
        delete_edit(s, args.package, edit_id)
        raise


def cmd_rollout(args) -> None:
    """Widen or complete an in-progress staged rollout."""
    args.status = "completed" if args.complete else "inProgress"
    if not args.complete and args.user_fraction is None:
        sys.exit("pass --user-fraction, or --complete to finish the rollout")
    if args.complete:
        args.user_fraction = None
    cmd_promote(args)


def cmd_halt(args) -> None:
    """Stop serving a release to new users. Existing installs are unaffected."""
    args.status = "halted"
    cmd_promote(args)


# ---------------------------------------------------------------------------- CLI


def add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--package", required=True, help="applicationId, e.g. com.example.app")
    p.add_argument("--key", help="service-account JSON key path")


def add_release_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--track", default="internal",
                   help="internal | alpha | beta | production | <named closed track>")
    p.add_argument("--status", default="completed", choices=VALID_STATUSES)
    p.add_argument("--user-fraction", type=float,
                   help="staged rollout fraction, 0 < f < 1 (0.1 = 10%%)")
    p.add_argument("--in-app-update-priority", type=int, choices=range(0, 6),
                   help="0-5, 5 highest. Immutable once rolled out.")
    p.add_argument("--release-name", help="human-readable release name in Play Console")
    p.add_argument("--release-notes", action="append", metavar="LOCALE=TEXT")
    p.add_argument("--release-notes-file", action="append", metavar="LOCALE=PATH")
    p.add_argument("--retain", action="append", type=int, default=[],
                   metavar="VERSIONCODE",
                   help="older version codes to keep on the track; repeatable")
    p.add_argument("--retain-existing", action="store_true",
                   help="read the track's current version codes and keep them all")
    p.add_argument("--country", action="append", metavar="CC",
                   help="ISO country code for countryTargeting; repeatable "
                        "(production inProgress only)")
    p.add_argument("--include-rest-of-world", action="store_true")
    p.add_argument("--changes-not-sent-for-review", action="store_true",
                   help="commit without auto-submitting for review")
    p.add_argument("--validate-only", action="store_true",
                   help="run edits.validate then discard the edit")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("whoami", help="verify credentials against the app")
    add_common(p)
    p.set_defaults(func=cmd_whoami)

    p = sub.add_parser("upload", help="upload an AAB and assign it to a track")
    add_common(p)
    p.add_argument("--aab", required=True)
    p.add_argument("--mapping", help="R8/ProGuard mapping.txt")
    p.add_argument("--native-symbols", help="zip of unstripped .so files")
    add_release_args(p)
    p.set_defaults(func=cmd_upload)

    p = sub.add_parser("promote", help="move an existing versionCode to a track")
    add_common(p)
    p.add_argument("--version-code", required=True, type=int)
    add_release_args(p)
    p.set_defaults(func=cmd_promote)

    p = sub.add_parser("rollout", help="widen or complete a staged rollout")
    add_common(p)
    p.add_argument("--version-code", required=True, type=int)
    p.add_argument("--complete", action="store_true", help="go to 100%%")
    add_release_args(p)
    p.set_defaults(func=cmd_rollout)

    p = sub.add_parser("halt", help="halt a rollout")
    add_common(p)
    p.add_argument("--version-code", required=True, type=int)
    add_release_args(p)
    p.set_defaults(func=cmd_halt)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
