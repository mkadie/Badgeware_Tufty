#!/bin/bash
# Put the cap versions of the stock apps on a Badgeware Tufty 2350 (disk mode).
#
#   tools/deploy_cap_apps.sh --mount /media/$USER/TUFTY     install
#   tools/deploy_cap_apps.sh --mount ... --restore DIR       put the stock files back
#
# Double-tap RESET for disk mode first; pass --mount explicitly (the Pico's
# CIRCUITPY drive may be mounted too).  Installs:
#   lib/capkit.py, qwstpad_badge.py, stick_tilt.py, sipnpuff_badge.py -> /system/lib
#   apps/<app>/__init__.py + cap.json           over the stock app (assets untouched)
#   apps/menu/__init__.py, app.py               the launcher with the plus marks
#   apps/cap_setup/                             the settings app
# Every stock file it overwrites is copied first to
# Badgeware_Tufty/backups/stock-before-cap-<time>/ (same layout as the drive).
# Then: udisksctl unmount -b $(findmnt -n -o SOURCE <mount>) and press RESET.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
TOP=$(cd "$HERE/.." && pwd)
DRIVER=$TOP/SipNPuff/host/micropython/sipnpuff_badge.py
MOUNT=""; RESTORE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --mount) MOUNT="$2"; shift 2;;
    --restore) RESTORE="$2"; shift 2;;
    *) echo "unknown option $1" >&2; exit 2;;
  esac
done
[ -n "$MOUNT" ] && [ -d "$MOUNT/apps/menu" ] || {
  echo "badge drive not found: pass --mount (double-tap RESET for disk mode)" >&2; exit 1; }

if [ -n "$RESTORE" ]; then
  [ -d "$RESTORE/apps" ] || { echo "no backup at $RESTORE" >&2; exit 1; }
  cp -r "$RESTORE/apps/." "$MOUNT/apps/"
  for d in "$HERE"/apps/*/; do
    a=$(basename "$d")
    rm -f "$MOUNT/apps/$a/cap.json"
  done
  rm -rf "$MOUNT/apps/cap_setup" "$MOUNT/lib/capkit.py" "$MOUNT/lib/qwstpad_badge.py" "$MOUNT/lib/stick_tilt.py"
  sync
  echo "stock files restored from $RESTORE (lib/sipnpuff_badge.py left; the game ships its own)"
  exit 0
fi

[ -f "$DRIVER" ] || { echo "no SipNPuff driver at $DRIVER" >&2; exit 1; }
BACK=$TOP/backups/stock-before-cap-$(date +%Y%m%d-%H%M%S)
n=0
for f in $(cd "$HERE" && find apps -type f -name '*.py' | sort); do
  if [ -f "$MOUNT/$f" ]; then
    mkdir -p "$BACK/$(dirname "$f")"
    cp "$MOUNT/$f" "$BACK/$f"
    n=$((n + 1))
  fi
done
echo "backed up $n badge files to $BACK"

mkdir -p "$MOUNT/lib"
cp "$HERE/lib/capkit.py" "$HERE/lib/qwstpad_badge.py" "$HERE/lib/stick_tilt.py" "$DRIVER" "$MOUNT/lib/"
for d in "$HERE"/apps/*/; do
  a=$(basename "$d")
  mkdir -p "$MOUNT/apps/$a"
  cp -r "$d." "$MOUNT/apps/$a/"
done
sync
echo "installed capkit + $(ls -d "$HERE"/apps/*/ | wc -l) app folders on $MOUNT -- eject and press RESET"
