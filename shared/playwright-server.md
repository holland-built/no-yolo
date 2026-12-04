# Playwright test server (Proxmox CT 128)

Browser tests run their browsers here instead of on the Mac. Built 2026-12-03 after test
Chrome runs on the Mac drove its load average to 153 on 14 cores.

- **Where:** Proxmox node `lab`, LXC **CT 128 "playwright"**, Debian 13,
  12 cores, 16 GB memory (raised from 8 and 12 on 2026-12-04), 30 GB disk, starts on boot.
- **Address:** `playwright` (the home DNS search domain completes it), a static address below the DHCP range, with A and
  PTR records on Technitium dns1 (the address itself is in the HomeSystems memory note).
- **Login:** `ssh root@playwright` (same keys as the Proxmox host).
- **Service:** Docker container `playwright`, image `mcr.microsoft.com/playwright:v1.59.1-noble`,
  running `playwright run-server --port 3000`, restart unless-stopped. Port 3000 listens on the
  container host's loopback only, so the only way in is SSH.

## Using it

```bash
~/.claude/shared/pw-remote.sh npx playwright test [args]
```

The script opens an SSH tunnel on a free local port and sets Playwright's own
`PW_TEST_CONNECT_WS_ENDPOINT` and `PW_TEST_CONNECT_EXPOSE_NETWORK=<loopback>`, so the remote
browsers can open the Mac's `localhost` test servers. No project code changes. SSH, not node,
makes the connection because macOS Local Network privacy blocks node from home-network addresses.

The server has 12 cores, so the script shares it out (added 2026-12-03, after two 12-browser
suites at once ran 60-70% slower and one hung run held a helper for 2 hours):

- **3 runs at once** across all chats (`PW_REMOTE_SLOTS`); a third prints "waiting for a
  test-server slot" and starts when one frees. Slots are locks on `~/.claude/state/pw-remote-slots/<n>.lock`, freed by macOS when a run ends.
- **4 browsers per run** at most (`PW_REMOTE_MAX_WORKERS`); a higher `--workers` is lowered.
- **20 minutes per run** (`PW_REMOTE_TIMEOUT_MIN`), then the whole run is stopped (exit 124).
  A full Wayfinder suite takes 5-9 minutes, so raise it only for a known longer suite.

Only tests that use Playwright's test fixtures (`page`, `browser`) go remote. A script that calls
`chromium.launch()` itself still runs on the Mac.

**Run on the Mac instead** only when the script says it cannot reach the server, and for picture
checks whose saved pictures end in `-darwin.png` (Linux renders fonts differently, so they would fail).

**Safari and iPhone checks** run here too, as WebKit at iPhone size, never the iPhone Simulator
(slow, Mac-bound, and not true to the phone, 2026-12-04). In the project's Playwright config:
`{ name: 'iphone', use: { ...devices['iPhone 15'] } }`, then
`pw-remote.sh npx playwright test --project=iphone`. Finish with one check on the real iPhone for
video playback and the Home Assistant app's own screens.

## Changing the Playwright version

The server and the project must use the same Playwright version. When a project moves to a new
`@playwright/test`, replace the container with the script kept on the server:

```bash
ssh root@playwright /root/playwright-update.sh 1.60.0
```

Each version runs as its own container: `playwright` (1.59.1, port 3000) and `playwright-1.62.1`
(port 3001). `pw-remote.sh` reads the project's `@playwright/test` version and picks the port from
its `case` list; add a line there when you start a container for a new version.

Proven 2026-12-03: Wayfinder `e2e/account-menu.spec.ts`, 7 passed in 32 s, no test Chrome
started on the Mac.
