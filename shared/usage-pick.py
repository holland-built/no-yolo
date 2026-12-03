#!/usr/bin/env python3
"""Which side builds: Claude or Codex? The one with more of its weekly plan limit left.

The other side checks, reviews and designs. Claude's numbers come from the status line, which
saves them to ~/.claude/state/claude-usage.json on every refresh. Codex's come from the newest
`rate_limits` entry in its session logs (~/.codex/sessions); one-off `codex exec --ephemeral`
calls write no log, so the Codex number can be days old, and the age is printed with it.

Usage: python3 -I usage-pick.py [--json]
Prints both numbers and the pick. A side whose number is missing, older than STALE_DAYS, or at its
5-hour limit cannot build; if neither can, Claude builds and Codex checks, the old default.
"""
import glob
import json
import os
import sys
import time
from datetime import datetime

HOME = os.path.expanduser("~")
CLAUDE_FILE = os.path.join(HOME, ".claude/state/claude-usage.json")
CODEX_SESSIONS = os.path.join(HOME, ".codex/sessions")
CODEX_FILES_TO_SCAN = 40
STALE_DAYS = 7          # older than this counts as unknown
FIVE_HOUR_FULL = 90     # a side this close to its 5-hour limit cannot build now


def claude_usage():
    try:
        with open(CLAUDE_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    limits = data.get("rate_limits") or {}
    week = (limits.get("seven_day") or {}).get("used_percentage")
    if week is None:
        return None
    return {"weekly_used": float(week), "saved_at": float(data.get("saved_at") or 0),
            "five_hour_used": (limits.get("five_hour") or {}).get("used_percentage")}


def codex_usage():
    files = glob.glob(os.path.join(CODEX_SESSIONS, "**", "*.jsonl"), recursive=True)
    files.sort(key=os.path.getmtime, reverse=True)
    best = None
    for path in files[:CODEX_FILES_TO_SCAN]:
        found = None
        try:
            with open(path, errors="ignore") as f:
                for line in f:
                    if '"rate_limits"' not in line:
                        continue
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        continue
                    limits = (entry.get("payload") or {}).get("rate_limits") or {}
                    week = five = None
                    for window in (limits.get("primary"), limits.get("secondary")):
                        if window and window.get("window_minutes") == 10080:
                            week = float(window["used_percent"])
                        elif window and window.get("window_minutes") == 300:
                            five = float(window["used_percent"])
                    if week is not None:
                        found = (week, five, entry.get("timestamp"))
        except OSError:
            continue
        if found:
            # The reading's own time, not the file's: a session appends other lines later.
            try:
                saved_at = datetime.fromisoformat(found[2].replace("Z", "+00:00")).timestamp()
            except (AttributeError, ValueError):
                saved_at = os.path.getmtime(path)
            # Keep the newest reading across files: a session file can be touched after its reading.
            if best is None or saved_at > best["saved_at"]:
                best = {"weekly_used": found[0], "five_hour_used": found[1], "saved_at": saved_at}
    return best


def age(saved_at):
    hours = (time.time() - saved_at) / 3600
    return f"{hours:.0f} h old" if hours >= 1 else "fresh"


def usable(side):
    """Known, not stale, and not at its 5-hour limit."""
    if side is None or time.time() - side["saved_at"] > STALE_DAYS * 86400:
        return False
    five = side.get("five_hour_used")
    return five is None or float(five) < FIVE_HOUR_FULL


def pick(claude, codex):
    claude_ok, codex_ok = usable(claude), usable(codex)
    if claude_ok and not codex_ok:
        return "claude", "Codex's number is missing, stale or at its 5-hour limit"
    if codex_ok and not claude_ok:
        return "codex", "Claude's number is missing, stale or at its 5-hour limit"
    if not (claude_ok or codex_ok):
        return "claude", "neither number is usable, so the default holds"
    if codex["weekly_used"] < claude["weekly_used"]:
        return "codex", "Codex has more of its weekly limit left"
    return "claude", "Claude has as much or more of its weekly limit left"


def main():
    claude, codex = claude_usage(), codex_usage()
    builder, reason = pick(claude, codex)
    checker = "codex" if builder == "claude" else "claude"
    if "--json" in sys.argv:
        print(json.dumps({"claude": claude, "codex": codex, "builder": builder,
                          "checker": checker, "reason": reason}))
        return
    for name, side in (("Claude", claude), ("Codex", codex)):
        if side:
            five = side.get("five_hour_used")
            five_text = f", {float(five):.0f}% of 5-hour" if five is not None else ""
            print(f"{name}: {side['weekly_used']:.0f}% of weekly limit used{five_text} ({age(side['saved_at'])})")
        else:
            print(f"{name}: unknown")
    print(f"Pick: {builder} builds, {checker} checks and designs ({reason}).")


if __name__ == "__main__":
    main()
