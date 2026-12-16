#!/usr/bin/env bash
# Stylized illustration of the rn-android-release skill in action (for the README demo GIF).
set -e

DIM='\033[2m'; B='\033[1m'; R='\033[0m'
PURPLE='\033[38;5;141m'; GREEN='\033[38;5;42m'; CYAN='\033[38;5;80m'; GRAY='\033[38;5;245m'; YELLOW='\033[38;5;221m'

p() { printf "$1$2$R\n"; sleep "${3:-0.5}"; }

printf "${GRAY}You:${R} "; sleep 0.4
printf "${B}build me a signed release AAB for the Play Store${R}\n"; sleep 0.9

p "" "" 0.2
p "$PURPLE" "⚡ Skill activated: ${B}rn-android-release${R}" 0.9
p "$GRAY" "   from claude-mobile-skills" 0.6
echo; sleep 0.3

p "$CYAN" "→ find . -name \"*.keystore\"" 0.5
p "$GREEN" "  ✓ release.keystore found — reusing (never regenerate a published key)" 0.9
p "$CYAN" "→ check versionCode" 0.5
p "$YELLOW" "  ↑ bumped 8 → 9 (Play rejects duplicates)" 0.9
p "$CYAN" "→ ./gradlew clean bundleRelease" 0.6
p "$GRAY" "  BUILD SUCCESSFUL in 1m 12s" 0.7
p "$CYAN" "→ jarsigner -verify app-release.aab" 0.5
p "$GREEN" "  ✓ signed with the release key (not debug)" 0.9
echo; sleep 0.3

p "$GREEN" "${B}✓ app-release.aab ready to upload${R}" 0.5
p "$GRAY" "  signed · versionCode bumped · verified · keystore kept out of git" 1.2
echo; sleep 0.8
