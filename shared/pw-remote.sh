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
set -euo pipefail

HOST="${PW_REMOTE_HOST:-playwright}"
PORT=$(/usr/bin/python3 -c 'import socket;s=socket.socket();s.bind(("localhost",0));print(s.getsockname()[1])')

/usr/bin/ssh -q -o BatchMode=yes -o ExitOnForwardFailure=yes -o ConnectTimeout=8 \
  -o StrictHostKeyChecking=accept-new -N -L "localhost:${PORT}:localhost:3000" "root@${HOST}" &
TUNNEL=$!
trap 'kill "$TUNNEL" 2>/dev/null || true' EXIT

# Ready only when the Playwright server itself answers through the tunnel (200), not when
# the local end of the tunnel opens, which happens even if the container is stopped.
READY=no
for _ in $(seq 1 50); do
  [ "$(/usr/bin/curl -s -o /dev/null -w '%{http_code}' "http://localhost:${PORT}/")" = 200 ] && { READY=yes; break; }
  kill -0 "$TUNNEL" 2>/dev/null || break
  sleep 0.2
done
[ "$READY" = yes ] || { echo "pw-remote: the Playwright server on $HOST is not answering; run the tests locally instead" >&2; exit 1; }

export PW_TEST_CONNECT_WS_ENDPOINT="ws://localhost:${PORT}/"
export PW_TEST_CONNECT_EXPOSE_NETWORK='<loopback>'
"$@"
