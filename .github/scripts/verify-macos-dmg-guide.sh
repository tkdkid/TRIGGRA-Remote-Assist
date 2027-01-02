#!/usr/bin/env bash
# Ensure both macOS installer architectures ship the same permissions guide.
# Read-only verification; does not launch or install the bundled application.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  printf 'Usage: %s installer.dmg expected-guide.txt\n' "$0" >&2
  exit 2
fi
dmg="$1"
guide="$2"
name="macOS Installation Guide.txt"
[[ -f "$dmg" && -f "$guide" ]] || { echo "DMG or guide missing" >&2; exit 1; }
mount="$(mktemp -d "${TMPDIR:-/tmp}/triggra-dmg-guide.XXXXXXXX")"
attached=false
cleanup() {
  if [[ "$attached" == true ]]; then
    if ! /usr/bin/hdiutil detach "$mount" >/dev/null; then
      echo "Unable to detach $mount; leaving mountpoint in place" >&2
      return
    fi
  fi
  /bin/rmdir "$mount"
}
trap cleanup EXIT
/usr/bin/hdiutil attach -readonly -nobrowse -mountpoint "$mount" "$dmg" >/dev/null
attached=true
if [[ ! -f "$mount/$name" ]] || ! /usr/bin/cmp -s "$guide" "$mount/$name"; then
  echo "Missing or different $name in $dmg" >&2
  exit 1
fi
/usr/bin/hdiutil detach "$mount" >/dev/null
attached=false
echo "Permissions guide verified inside $dmg."
