#!/bin/bash
# Run a Playwright test command with the browsers on the Proxmox test server
# (CT 128, playwright), so they don't load the Mac.
#
#   ~/.claude/shared/pw-remote.sh npx playwright test [args]
#
# How: an SSH tunnel (macOS blocks node, but not ssh, from reaching home-network
# addresses) on a free local port, then Playwright's own settings point the test
# runner at it. EXPOSE_NETWORK lets the remote browsers open the Mac's localhost
# test servers. Each run gets its own port, so several chats can run at once.
# Server version must match the project's @playwright/test (1.59.1 on 2026-12-03);
# see ~/.claude/shared/playwright-server.md to change it.
#
# Limits, because the server has 8 cores and runs from several chats share it (2026-12-03:
# two 12-browser suites at once ran 60-70% slower, and one hung run held a helper 2 hours):
#   PW_REMOTE_SLOTS (3)        runs at once across all chats; the rest wait their turn
#   PW_REMOTE_MAX_WORKERS (4)  a higher --workers / -j is lowered to this
#   PW_REMOTE_TIMEOUT_MIN (20) the run is stopped after this many minutes
# After a timeout: rerun with --last-failed, then split leftover test files across up to
# 3 test-server slots. Use --timeout=60000 --retries=0, count failures across runs, and stop
# and report after the same test fails twice. Keep the last-run report for --last-failed;
# use explicit file lists and separate output folders for simultaneous leftover runs.
# Stay inside the helper's own time limit; hand unfinished tests back when it expires.
# Deploy changes to this file by writing a new file and os.replace, so running shells
# finish reading their original copy.
set -euo pipefail

HOST="${PW_REMOTE_HOST:-playwright}"
# One server per Playwright version, because client and server must match. Add a version here
# after starting its container (playwright-server.md, "Changing the Playwright version").
PW_VERSION=$(node -p 'require("@playwright/test/package.json").version' 2>/dev/null || true)
case "$PW_VERSION" in
  1.59.1|"") SERVER_PORT=3000 ;;
  1.62.1) SERVER_PORT=3001 ;;
  *) echo "pw-remote: no test server for Playwright $PW_VERSION yet; see ~/.claude/shared/playwright-server.md to add one" >&2; exit 1 ;;
esac
SLOTS="${PW_REMOTE_SLOTS:-3}"
MAX_WORKERS="${PW_REMOTE_MAX_WORKERS:-4}"
TIMEOUT_SEC=$(/usr/bin/python3 -c 'import sys;print(max(1,int(float(sys.argv[1])*60)))' "${PW_REMOTE_TIMEOUT_MIN:-20}")
SLOT_ROOT="${PW_REMOTE_SLOT_ROOT:-$HOME/.claude/state/pw-remote-slots}"

# Lower any --workers above the cap; a percentage becomes the cap. With no flag the project's
# own config decides (Wayfinder and Bloxsmith both set 1).
ARGS=()
NEXT_IS_WORKERS=no
for a in "$@"; do
  if [ "$NEXT_IS_WORKERS" = yes ]; then
    NEXT_IS_WORKERS=no
    if [[ "$a" =~ %$ ]] || { [[ "$a" =~ ^[0-9]+$ ]] && [ "$a" -gt "$MAX_WORKERS" ]; }; then a="$MAX_WORKERS"; fi
  elif [[ "$a" =~ ^(--workers=|-j=?)([0-9]+%?)$ ]]; then
    flag="${BASH_REMATCH[1]}" n="${BASH_REMATCH[2]}"
    if [[ "$n" =~ %$ ]] || [ "$n" -gt "$MAX_WORKERS" ]; then a="${flag}${MAX_WORKERS}"; fi
  elif [ "$a" = --workers ] || [ "$a" = -j ]; then
    NEXT_IS_WORKERS=yes
  fi
  ARGS+=("$a")
done
[ "${ARGS[*]}" = "$*" ] || echo "pw-remote: browsers at once lowered to $MAX_WORKERS (PW_REMOTE_MAX_WORKERS)" >&2

# Take a slot: an exclusive lock on one of the slot files, held through fd 4. macOS frees the
# lock by itself when the last process holding fd 4 ends (this script, the tunnel, the run and
# anything it started), so a crashed run never leaves a slot taken and two runs never share one.
mkdir -p "$SLOT_ROOT"
SAID_WAITING=no
while :; do
  GOT=no
  for i in $(seq 1 "$SLOTS"); do
    exec 4>>"$SLOT_ROOT/$i.lock"
    if /usr/bin/python3 -I -c 'import fcntl; fcntl.flock(4, fcntl.LOCK_EX | fcntl.LOCK_NB)' 2>/dev/null; then
      GOT=yes; break
    fi
    exec 4>&-
  done
  [ "$GOT" = yes ] && break
  [ "$SAID_WAITING" = yes ] || { echo "pw-remote: waiting for a test-server slot ($SLOTS runs at once)" >&2; SAID_WAITING=yes; }
  sleep 2
done

PORT=$(/usr/bin/python3 -c 'import socket;s=socket.socket();s.bind(("localhost",0));print(s.getsockname()[1])')

/usr/bin/ssh -q -o BatchMode=yes -o ExitOnForwardFailure=yes -o ConnectTimeout=8 \
  -o ServerAliveInterval=15 -o ServerAliveCountMax=3 \
  -o StrictHostKeyChecking=accept-new -N -L "localhost:${PORT}:localhost:${SERVER_PORT}" "root@${HOST}" &
TUNNEL=$!
cleanup() {
  kill "$TUNNEL" 2>/dev/null || true
  return 0
}
trap cleanup EXIT

# Ready only when the Playwright server itself answers through the tunnel (200), not when
# the local end of the tunnel opens, which happens even if the container is stopped.
READY=no
for _ in $(seq 1 50); do
  [ "$(/usr/bin/curl -s --max-time 2 -o /dev/null -w '%{http_code}' "http://localhost:${PORT}/")" = 200 ] && { READY=yes; break; }
  kill -0 "$TUNNEL" 2>/dev/null || break
  sleep 0.2
done
[ "$READY" = yes ] || { echo "pw-remote: the Playwright server on $HOST is not answering; run the tests locally instead" >&2; exit 1; }

export PW_TEST_CONNECT_WS_ENDPOINT="ws://localhost:${PORT}/"
export PW_TEST_CONNECT_EXPOSE_NETWORK='<loopback>'

# The time limit stops the whole run (its own process group), not just npx. Python does it
# because macOS has no `timeout`. Ctrl+C and stop signals reach the run as themselves; anything
# still alive 5 s later is killed, and so is anything left in the group when the run ends.
exec 3<&0
/usr/bin/python3 -I -c '
import os, signal, subprocess, sys, time
limit, label, cmd = float(sys.argv[1]), sys.argv[2], sys.argv[3:]
p = subprocess.Popen(cmd, start_new_session=True)
def group(sig):
    try: os.killpg(p.pid, sig)
    except (ProcessLookupError, PermissionError): pass
stopping_since = None
def forward(sig, _frame):
    global stopping_since
    group(sig)
    stopping_since = stopping_since or time.time()
for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP): signal.signal(s, forward)
deadline, timed_out = time.time() + limit, False
while True:
    try:
        rc = p.wait(timeout=1)
        break
    except subprocess.TimeoutExpired:
        now = time.time()
        if not timed_out and now >= deadline:
            print(f"pw-remote: stopped after {label} min (PW_REMOTE_TIMEOUT_MIN)", file=sys.stderr)
            print("pw-remote: rerun with --last-failed; split leftover files across up to 3 slots "
                  "with separate output folders. Use --timeout=60000 --retries=0; after the "
                  "same test fails twice, stop and report it. Keep within the helper deadline.",
                  file=sys.stderr)
            timed_out = True
            group(signal.SIGTERM)
            stopping_since = stopping_since or now
        if stopping_since and now - stopping_since >= 5:
            group(signal.SIGKILL)
group(signal.SIGKILL)  # leftovers that outlived the main command
sys.exit(124 if timed_out else (128 - rc if rc < 0 else rc))
' "$TIMEOUT_SEC" "${PW_REMOTE_TIMEOUT_MIN:-20}" "${ARGS[@]}" <&3 &
RUNNER=$!
trap 'kill -INT "$RUNNER" 2>/dev/null' INT
trap 'kill -TERM "$RUNNER" 2>/dev/null' TERM
trap 'kill -HUP "$RUNNER" 2>/dev/null' HUP
STATUS=0
wait "$RUNNER" || STATUS=$?
# A signal interrupts the first wait; wait again for the runner to finish stopping.
while kill -0 "$RUNNER" 2>/dev/null; do wait "$RUNNER" && STATUS=0 || STATUS=$?; done
exit "$STATUS"
