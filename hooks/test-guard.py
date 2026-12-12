#!/usr/bin/env python3
"""Claude/Codex PreToolUse hook (Bash): keep browser tests off the Mac; no tests at high load.

Codex CLI 0.172.0 normalizes shell/exec_command to Bash + tool_input.command,
just like Claude, and accepts the same hookSpecificOutput deny response below.
See https://developers.openai.com/codex/hooks (PreToolUse and Tool coverage).

Added 2026-12-04 after test browsers, two booted iPhone Simulators and builders drove the Mac's
load to 260-590 and it crashed. Denies, with the way to do it instead:
- the iPhone Simulator (`simctl boot`, `open -a Simulator`): use WebKit at iPhone size on the
  test server (~/.claude/shared/playwright-server.md);
- `playwright test` or a project's e2e script not run through ~/.claude/shared/pw-remote.sh.
  `PW_LOCAL=1` in the command allows it, for `-darwin.png` picture checks or a server outage;
- any test run (playwright, vitest, jest, `npm test`, `node --test`, `go test`) while the Mac's
  1-minute load is over LOAD_LIMIT.
A guard against ordinary commands, not a sandbox.
"""
import json
import os
import re
import sys

LOAD_LIMIT = 40

SIMULATOR = re.compile(r"\bsimctl\s+boot\b|open\s+(-a\s+)?['\"]?Simulator\b")
BROWSER_TEST = re.compile(r"\bplaywright\s+test\b|\be2e\.sh\b|\btest:e2e\b")
ANY_TEST = re.compile(r"\bplaywright\s+test\b|\be2e\.sh\b|\bvitest\b|\bjest\b|\bnpm\s+(run\s+)?test\b|"
                      r"\bnode\s+--test\b|\bgo\s+test\b")


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return
    cmd = tool_input.get("command")
    if not isinstance(cmd, str):
        return
    # Reading or searching a file that mentions these words is not running them.
    if re.match(r"\s*(cat|grep|rg|sed|head|tail|less|ls|echo|git|ps|pgrep|pkill|kill)\b", cmd):
        return
    if re.search(r"playwright\s+test\b[^|;&]*--list\b", cmd):
        return
    # Text inside quotes (a commit message, a PR body) is not a command being run.
    cmd = re.sub(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'', '""', cmd)
    if SIMULATOR.search(cmd):
        deny("The iPhone Simulator is not used any more (slow, Mac-bound, not true to the phone). "
             "Test with Playwright WebKit at iPhone size on the test server: "
             "~/.claude/shared/pw-remote.sh npx playwright test --project=iphone "
             "(setup in ~/.claude/shared/playwright-server.md).")
    if ANY_TEST.search(cmd):
        load = os.getloadavg()[0]
        if load > LOAD_LIMIT:
            deny(f"The Mac's load is {load:.0f} (limit {LOAD_LIMIT}); tests now would be slow and "
                 "fail falsely. Watch `uptime` until the 1-minute load is under "
                 f"{LOAD_LIMIT}, then run it.")
    if BROWSER_TEST.search(cmd) and "pw-remote.sh" not in cmd and "PW_LOCAL=1" not in cmd:
        deny("Browser tests run on the test server, not the Mac: put "
             "~/.claude/shared/pw-remote.sh in front (for example "
             "`~/.claude/shared/pw-remote.sh npx playwright test ...`). Only for -darwin.png "
             "picture checks or when that script says the server is down, add PW_LOCAL=1.")


if __name__ == "__main__":
    main()
