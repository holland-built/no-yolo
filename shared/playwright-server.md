# Playwright test server (Proxmox CT 128)

Browser tests run their browsers here instead of on the Mac. Built 2026-12-03 after test
Chrome runs on the Mac drove its load average to 153 on 14 cores.

- **Where:** Proxmox node `lab`, LXC **CT 128 "playwright"**, Debian 13,
  8 cores, 12 GB memory, 30 GB disk, starts on boot.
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
Several runs at once are fine; each gets its own tunnel.

Only tests that use Playwright's test fixtures (`page`, `browser`) go remote. A script that calls
`chromium.launch()` itself still runs on the Mac.

**Run on the Mac instead** when the script says it cannot reach the server, for Safari or the
iPhone Simulator, and for picture checks whose saved pictures end in `-darwin.png` (Linux renders
fonts differently, so they would fail).

## Changing the Playwright version

The server and the project must use the same Playwright version. When a project moves to a new
`@playwright/test`, replace the container with the script kept on the server:

```bash
ssh root@playwright /root/playwright-update.sh 1.60.0
```

Projects on different versions at the same time: run a second container on port 3001 and pass
that port through a copy of the script.

Proven 2026-12-03: Wayfinder `e2e/account-menu.spec.ts`, 7 passed in 32 s, no test Chrome
started on the Mac.
