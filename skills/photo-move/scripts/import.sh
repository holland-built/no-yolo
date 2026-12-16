#!/bin/bash
# import.sh - load a Google Photos Takeout export (all its .zip parts) into one Immich user with immich-go.
#
# Inputs (flags or the same-named env vars):
#   --immich-go PATH   the immich-go binary (the real run used v0.32.0, upload from-google-photos)
#   --zips 'GLOB'      quoted glob of every Takeout part, e.g. '/photos/takeout/takeout-2026*.zip'
#   --expect N         how many parts Google said the export has; refuses to start on any other count
#   --tz ZONE          the owner's time zone, e.g. America/New_York
#   --log DIR          where immich-go's log and output go
#   --dry-run          let immich-go read everything but upload nothing (do this first)
#   IMMICH_URL, IMMICH_KEY_FILE as in common.py
# Changes: adds photos and videos to the key owner's Immich library (never deletes). Import all parts
# in ONE run: Google splits a photo and its .json date file across parts.
# Known result of the real run: immich-go reports "server asset upgraded" for same-name items and can
# drop some files (an "upgrade" deletes the older same-named asset), and its XMP sidecar dates came out
# in UTC (4-5 h off). Into a library that already holds photos, use an API key without asset-delete
# permission so an upgrade cannot remove anything. Always run verify.py after.
set -euo pipefail
GO=${IMMICH_GO:-}; ZIPS=${TAKEOUT_ZIPS:-}; EXPECT=${TAKEOUT_PARTS:-}; TZN=${IMMICH_TZ:-}; LOG=${IMPORT_LOG_DIR:-}; DRY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --immich-go) GO=$2; shift 2;;
    --zips) ZIPS=$2; shift 2;;
    --expect) EXPECT=$2; shift 2;;
    --tz) TZN=$2; shift 2;;
    --log) LOG=$2; shift 2;;
    --dry-run) DRY=--dry-run; shift;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
URL=${IMMICH_URL:-http://localhost:2283}
: "${IMMICH_KEY_FILE:?set IMMICH_KEY_FILE}"
[ -n "$GO" ] && [ -x "$GO" ] || { echo "immich-go not found: --immich-go PATH"; exit 1; }
[ -n "$ZIPS" ] && [ -n "$EXPECT" ] && [ -n "$TZN" ] && [ -n "$LOG" ] || { echo "need --zips --expect --tz --log"; exit 1; }
# shellcheck disable=SC2206
FILES=( $ZIPS )
[ -f "${FILES[0]}" ] || { echo "no file matches $ZIPS"; exit 1; }
[ "${#FILES[@]}" = "$EXPECT" ] || { echo "expected $EXPECT zips, found ${#FILES[@]}"; exit 1; }
for f in "${FILES[@]}"; do [ -r "$f" ] || { echo "cannot read $f"; exit 1; }; done
mkdir -p "$LOG"
stamp=$(date +%Y%m%d-%H%M%S)
echo "importing ${#FILES[@]} parts ${DRY:+(dry run)}; log $LOG/import-$stamp.log"
"$GO" upload from-google-photos --server "$URL" --api-key "$(tr -d '\r\n' < "$IMMICH_KEY_FILE")" \
  $DRY --no-ui --pause-immich-jobs=false --include-unmatched --on-errors continue --concurrent-tasks 4 \
  --time-zone "$TZN" --log-file "$LOG/import-$stamp.log" "${FILES[@]}" > "$LOG/import-$stamp.out" 2>&1 || echo "immich-go exited with code $? (the real run also ended non-zero)"
echo "summary at the end of $LOG/import-$stamp.out; next: verify.py zips"
