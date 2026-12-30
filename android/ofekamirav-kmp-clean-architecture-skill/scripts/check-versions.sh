#!/usr/bin/env bash
set -e

# Version freshness + KMP-compatibility check.
# For every dependency: latest STABLE version (pre-releases filtered out), and for
# KMP-flagged artifacts, proof that the version ships an iOS target on Maven Central
# (an -iosarm64 / -uikitarm64 variant). Source of truth: repo1.maven.org (official).

echo "=== KMP Skill Version Freshness Check ==="
echo "Date: $(date -u +%Y-%m-%d)"
echo "Legend: KMP-OK = -iosArm64 artifact verified on Maven Central; ANDROID/JVM = no iOS artifact (restrict to androidMain); n/a = plugin/tooling"
echo

# strict stable whitelist: plain numeric versions only (2.2.0, 1.10.2) —
# rejects every alpha/beta/rc/dev/eap/snapshot/compat variant by construction
STABLE_RE='^[0-9]+(\.[0-9]+){1,3}$'

# latest stable from Maven Central: newest-first gav query, keep first whitelisted
latest_stable() {
    local group="$1" artifact="$2"
    curl -sf "https://search.maven.org/solrsearch/select?q=g:${group}+AND+a:${artifact}&core=gav&rows=100&wt=json" \
        | grep -oE '"v":"[^"]+"' | cut -d'"' -f4 \
        | grep -E "$STABLE_RE" | head -1
}

# latest stable from Google Maven (androidx / AGP live there, NOT on Maven Central)
google_latest_stable() {
    local group="$1" artifact="$2"
    local gpath="${group//.//}"
    curl -sf "https://dl.google.com/android/maven2/${gpath}/${artifact}/maven-metadata.xml" \
        | grep -oE '<version>[^<]+</version>' | sed 's/<[^>]*>//g' \
        | grep -E "$STABLE_RE" | tail -1
}

# does <group>:<artifact>-iosarm64:<version> (or -uikitarm64) exist at the official repo?
has_ios_target() {
    local group="$1" artifact="$2" version="$3" repo="${4:-central}"
    local gpath="${group//.//}"
    for suffix in iosarm64 uikitarm64; do
        if [ "$repo" = "google" ]; then
            curl -sf "https://dl.google.com/android/maven2/${gpath}/${artifact}-${suffix}/maven-metadata.xml" \
                | grep -q "<version>${version}</version>" && return 0
        else
            curl -sf -o /dev/null -I "https://repo1.maven.org/maven2/${gpath}/${artifact}-${suffix}/${version}/" && return 0
        fi
    done
    return 1
}

mc() {
    local name="$1" group="$2" artifact="$3" kmp="${4:-kmp}" repo="${5:-central}"
    local latest status
    if [ "$repo" = "google" ]; then
        latest=$(google_latest_stable "$group" "$artifact" || true)
    else
        latest=$(latest_stable "$group" "$artifact" || true)
    fi
    if [ -z "$latest" ]; then
        printf "%-32s %-16s %s\n" "$name:" "UNKNOWN" "UNKNOWN"
        return
    fi
    if [ "$kmp" = "kmp" ]; then
        if has_ios_target "$group" "$artifact" "$latest" "$repo"; then
            status="KMP-OK"
        else
            status="ANDROID/JVM"
        fi
    else
        status="n/a"
    fi
    printf "%-32s %-16s %s\n" "$name:" "$latest" "$status"
}

echo "--- Core ---"
mc "Kotlin"                    "org.jetbrains.kotlin" "kotlin-stdlib" "tooling"
mc "Coroutines"                "org.jetbrains.kotlinx" "kotlinx-coroutines-core"
mc "Serialization"             "org.jetbrains.kotlinx" "kotlinx-serialization-json"
mc "Datetime"                  "org.jetbrains.kotlinx" "kotlinx-datetime"

echo "--- DI ---"
mc "Koin Core"                 "io.insert-koin" "koin-core"
mc "Koin Compose"              "io.insert-koin" "koin-compose"

echo "--- Networking ---"
mc "Ktor Client Core"          "io.ktor" "ktor-client-core"

echo "--- Persistence ---"
mc "SqlDelight Runtime"        "app.cash.sqldelight" "runtime"
mc "Room Runtime"              "androidx.room" "room-runtime" "kmp" "google"
mc "DataStore Prefs Core"      "androidx.datastore" "datastore-preferences-core" "kmp" "google"

echo "--- Firebase (gitlive) ---"
mc "Firebase Auth"             "dev.gitlive" "firebase-auth"
mc "Firebase Firestore"        "dev.gitlive" "firebase-firestore"

echo "--- Compose Multiplatform ---"
mc "CMP Runtime"               "org.jetbrains.compose.runtime" "runtime"

echo "--- iOS Interop ---"
mc "SKIE Annotations"          "co.touchlab.skie" "configuration-annotations" "tooling"

echo "--- Build ---"
mc "AGP"                       "com.android.tools.build" "gradle" "tooling" "google"
mc "BuildKonfig"               "com.codingfeline.buildkonfig" "buildkonfig-gradle-plugin" "tooling"

echo
echo "Rules:"
echo "  - Only versions above are stable releases (alpha/beta/rc/dev/eap/snapshot filtered)."
echo "  - KMP-OK: safe for commonMain. ANDROID/JVM: androidMain only or wait for KMP support."
echo "  - UNKNOWN: query failed or no stable release found -> manual review."
echo "Compare against reference/tech-stack.md. Update skill on major-version changes."
