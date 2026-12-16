#!/usr/bin/env bash
# Regression tests for an app that ships auth libraries with auth turned off.
# Needs only JDK 17+. Run from anywhere: tests/run.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILL="$ROOT/skills/play-data-safety"
APP="$ROOT/tests/fixtures/no-auth-app"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP" "$APP/play-data-safety" "$APP/app/google-services.json"' EXIT
fails=0
ok()   { echo "  ok   $1"; }
bad()  { echo "  FAIL $1"; fails=$((fails + 1)); }

echo "1. No google-services.json: Firebase SDKs are inactive, no auth rows drafted"
java "$SKILL/scripts/Scan.java" "$APP" --skill-dir "$SKILL" --no-gradle --out "$TMP/scan" > "$TMP/scan.log" 2>&1 \
  || { cat "$TMP/scan.log"; bad "scan ran"; }
draft="$TMP/scan/play_data_safety.draft.md"
grep -q "Personal info / User IDs" "$draft" && bad "User IDs drafted for inactive Firebase Auth" || ok "no User IDs row"
grep -q "inactive SDKs (no rows drafted):.*Firebase Authentication" "$TMP/scan.log" && ok "Firebase Auth reported inactive" || bad "Firebase Auth not reported inactive"
grep -q "Purchase history" "$draft" && ok "RevenueCat row still drafted" || bad "RevenueCat row missing"

echo "2. Firebase configured, auth off: --check needs the exclusion"
echo '{}' > "$APP/app/google-services.json"
cat > "$TMP/decl.md" <<'EOF'
# Play Data Safety — No-auth fixture

## Data collection and security

- **Does your app collect or share any of the required user data types?** Yes
- **Is all of the user data collected by your app encrypted in transit?** Yes
- **Do you provide a way for users to request that their data is deleted?** Yes
- **Data deletion URL:** https://example.com/privacy
- **Account creation method:** None
- **Accounts created outside the app:** No

## Data types collected

| Data type | Collected | Processed ephemerally | Required, or users choose | Shared | Purpose | Source |
|---|---|---|---|---|---|---|
| App activity / App interactions | Yes | No | Users can choose whether this data is collected | No | Analytics | Firebase Analytics, PostHog |
| Device or other IDs / Device or other IDs | Yes | No | Users can choose whether this data is collected | No | Analytics | Firebase Analytics, PostHog |
| Financial info / Purchase history | Yes | No | Data collection is required | No | App functionality | RevenueCat |
| Location / Approximate location | Yes | No | Users can choose whether this data is collected | No | Analytics | Firebase Analytics |
EOF
java "$SKILL/scripts/Scan.java" "$APP" --skill-dir "$SKILL" --no-gradle --check "$TMP/decl.md" > "$TMP/check1.log" 2>&1
[ $? -eq 4 ] && grep -q "Personal info / User IDs" "$TMP/check1.log" && ok "fails without the exclusion" || { cat "$TMP/check1.log"; bad "should fail on User IDs"; }
printf '\n## Not collected\n\n- Personal info / User IDs — Firebase Auth ships but sign-in is off\n' >> "$TMP/decl.md"
java "$SKILL/scripts/Scan.java" "$APP" --skill-dir "$SKILL" --no-gradle --check "$TMP/decl.md" > "$TMP/check2.log" 2>&1 \
  && ok "passes with the exclusion" || { cat "$TMP/check2.log"; bad "should pass with the exclusion"; }

echo "3. CSV for a no-account app"
java "$SKILL/scripts/DataSafetyCsv.java" "$TMP/decl.md" "$SKILL/reference/play-data-safety-template.csv" "$TMP/out.csv" > "$TMP/csv.log" 2>&1 \
  || { cat "$TMP/csv.log"; bad "CSV generated"; }
grep -q "^PSL_SUPPORTED_ACCOUNT_CREATION_METHODS,PSL_ACM_NONE,true," "$TMP/out.csv" && ok "account method = None" || bad "account method not None"
grep -q "^PSL_ACCOUNT_DELETION_URL,,," "$TMP/out.csv" && ok "account-deletion URL left blank" || bad "account-deletion URL filled for a no-account app"
grep -q "4 data type(s)" "$TMP/csv.log" && ok "Not collected section ignored by the CSV" || bad "CSV data-type count wrong"

echo
[ $fails -eq 0 ] && echo "PASS" || { echo "$fails FAILED"; exit 1; }
