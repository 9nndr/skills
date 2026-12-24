#!/usr/bin/env bash
# Helpers for driving an emulator from the shell (bash or zsh). Source it:  source adb_ui.sh
# Respects ANDROID_SERIAL when several devices are connected.

# Prints one line per node that has text or a content description, with its bounds.
ui_dump() {
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1
  adb shell cat /sdcard/ui.xml | tr '>' '\n' \
    | grep -o 'text="[^"]*".*content-desc="[^"]*".*bounds="[^"]*"' \
    | sed -E 's/ (resource-id|class|package|checkable|checked|clickable|enabled|focusable|focused|scrollable|long-clickable|password|selected|index)="[^"]*"//g' \
    | grep -v 'text="" content-desc=""'
}

# Taps the centre of the first node whose dump line contains PATTERN (fixed string), e.g.
#   tap_by 'text="Start game"'      tap_by 'content-desc="Add 1 to Alex"'
# Retries for a few seconds while the screen settles. Returns 1 if the node never appears.
tap_by() {
  local pattern="$1" wait="${2:-1.5}" coords
  for _ in 1 2 3 4; do
    coords=$(ui_dump | grep -F -- "$pattern" | head -1 \
      | grep -oE 'bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]' | grep -oE '[0-9]+' | tr '\n' ' ')
    if [ -n "$coords" ]; then
      local x1 y1 x2 y2
      read -r x1 y1 x2 y2 <<< "$coords"   # works in both bash and zsh
      adb shell input tap $(( (x1 + x2) / 2 )) $(( (y1 + y2) / 2 ))
      sleep "$wait"
      return 0
    fi
    sleep 1
  done
  echo "tap_by: '$pattern' not found" >&2
  return 1
}

# Long-presses the node matching PATTERN for MILLIS milliseconds (e.g. hold-to-repeat buttons).
hold_by() {
  local pattern="$1" millis="${2:-2000}" coords
  coords=$(ui_dump | grep -F -- "$pattern" | head -1 \
    | grep -oE 'bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]' | grep -oE '[0-9]+' | tr '\n' ' ')
  [ -n "$coords" ] || { echo "hold_by: '$pattern' not found" >&2; return 1; }
  local x1 y1 x2 y2
  read -r x1 y1 x2 y2 <<< "$coords"
  local x=$(( (x1 + x2) / 2 )) y=$(( (y1 + y2) / 2 ))
  adb shell input swipe "$x" "$y" "$x" "$y" "$millis"
}

# Saves a PNG of the current screen to DIR/NAME.png.
capture() {
  local dir="$1" name="$2"
  mkdir -p "$dir"
  adb exec-out screencap -p > "$dir/$name.png"
}
