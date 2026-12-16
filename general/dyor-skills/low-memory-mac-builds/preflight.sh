#!/usr/bin/env bash
# usage: preflight.sh build|simulator|emulator
# Exit 0 = OK to start. Exit 1 = something heavy is in the way (listed). Exit 2 = bad usage.
# Reads only; stops nothing.
#
# Publisher upload locks (<app>/.publisher.lock) are looked for under $LOWMEM_LOCK_DIRS
# (colon-separated); default: ~/Projects and ~/DyorProjects, whichever exist.
want="${1:-}"
case "$want" in build|simulator|emulator) ;; *) echo "usage: $0 build|simulator|emulator" >&2; exit 2 ;; esac

ram_gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
blockers=()
add() { blockers+=("$1"); }

# pids whose program has this name (a regex) and whose arguments match. The program path
# comes from `comm`, so paths with spaces (Android Studio's bundled Java) still match.
match() {
  ps -axo pid=,comm= | while read -r pid comm; do
    [[ "${comm##*/}" =~ $1 ]] || continue
    args="$(ps -o command= -p "$pid" 2>/dev/null)"
    [[ "$args" =~ $2 ]] && printf '%s ' "$pid"
  done
}

# An xcodebuild that is building (not -list, -version, -showBuildSettings).
x=$(match '^xcodebuild$' ' (build|archive|test|build-for-testing|test-without-building|-exportArchive)( |$)')
[ -n "$x" ] && add "Xcode build running (pid ${x% })"

# A command-line Gradle build: the wrapper client lives only while it runs.
g=$(match '^java$' '(GradleWrapperMain|gradle-wrapper\.jar)')
[ -n "$g" ] && add "Gradle build running (pid ${g% })"

# Android Studio builds have no wrapper client; a busy daemon gives them away.
d=$(ps -axo pid=,pcpu=,command= | awk '/GradleDaemon|KotlinCompileDaemon/ && !/awk/ && $2 > 40 { printf "%s ", $1 }')
[ -z "$g" ] && [ -n "$d" ] && add "Gradle or Kotlin daemon is busy (pid ${d% })"

IFS=: read -r -a dirs <<< "${LOWMEM_LOCK_DIRS:-$HOME/Projects:$HOME/DyorProjects}"
for dir in "${dirs[@]}"; do
  [ -d "$dir" ] || continue
  while IFS= read -r lock; do
    [ -n "$lock" ] && add "Publisher lock present (check it is not stale): $lock"
  done < <(find "$dir" -maxdepth 5 -name .publisher.lock -not -path '*/node_modules/*' 2>/dev/null)
done

emu=$(match '^qemu-system' '.')
sims=$(xcrun simctl list devices 2>/dev/null | awk '/\(Booted\)/ { sub(/^ +/, ""); sub(/ \(.*/, ""); print }' | paste -sd ';' -)

if [ "$ram_gb" -le 16 ]; then
  [ -n "$emu" ] && add "Android emulator running (pid ${emu% })"
  if [ -n "$sims" ]; then
    if [ "$want" = "simulator" ]; then add "an iOS simulator is already booted (reuse it if it is the one you need): $sims"
    else add "iOS simulator booted: $sims"; fi
  fi
fi

echo "RAM ${ram_gb} GB; swap used $(sysctl -n vm.swapusage | awk '{print $6}')"
[ "$ram_gb" -gt 16 ] && echo "note: over 16 GB, so emulators and simulators are not treated as blockers"
if pgrep -fq "Android Studio" 2>/dev/null; then echo "note: Android Studio is open; it uses memory too"; fi
if [ ${#blockers[@]} -eq 0 ]; then echo "OK to start: $want"; exit 0; fi
echo "WAIT before starting $want:"
printf '  - %s\n' "${blockers[@]}"
exit 1
