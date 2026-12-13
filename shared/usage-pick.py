#!/usr/bin/env python3
"""Which side builds: Claude or Codex? The one with more weekly credit left per hour until its reset.

Unused credit is lost at the reset, so 35% that expires tonight is used before 100% that lasts all week.
When at least SPARE_LEFT percent is left within SPARE_HOURS of a reset, the side is "spare": codex.md,
"Spare credit", says how to use it up.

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
import math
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
WEEK_HOURS = 168
KEEP_LEFT = 10          # the last 10% stays for the user's own chats (hooks/helper-guard.py agrees)
SPARE_LEFT = 15
SPARE_HOURS = 24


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
            "five_hour_used": (limits.get("five_hour") or {}).get("used_percentage"),
            "resets_at": (limits.get("seven_day") or {}).get("resets_at")}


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
                    week = five = resets_at = None
                    for window in (limits.get("primary"), limits.get("secondary")):
                        if window and window.get("window_minutes") == 10080:
                            week = float(window["used_percent"])
                            resets_at = window.get("resets_at")
                        elif window and window.get("window_minutes") == 300:
                            five = float(window["used_percent"])
                    if week is not None:
                        found = (week, five, entry.get("timestamp"), resets_at)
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
                best = {"weekly_used": found[0], "five_hour_used": found[1], "saved_at": saved_at,
                        "resets_at": found[3]}
    return best


def age(saved_at):
    hours = (time.time() - saved_at) / 3600
    return f"{hours:.0f} h old" if hours >= 1 else "fresh"


def after_reset(side, now):
    """A reading from before its own reset describes last week, so count the new week as unused.

    Calling it unknown instead would stop Codex from building until someone opens the Codex app,
    because its `--ephemeral` builds never save a newer reading.
    """
    if side is None:
        return None
    reset = side.get("resets_at")
    if isinstance(reset, bool) or not isinstance(reset, (int, float)) or not math.isfinite(reset):
        return dict(side, resets_at=None)
    if reset <= now:
        return dict(side, weekly_used=0.0, resets_at=None)
    return side


def read_usage():
    now = time.time()
    return after_reset(claude_usage(), now), after_reset(codex_usage(), now)


def hours_left(side):
    """Hours until the weekly reset; a full week when the reset time is unknown."""
    if not side.get("resets_at"):
        return WEEK_HOURS
    return max((side["resets_at"] - time.time()) / 3600, 0)


def left_per_hour(side):
    left = 100 - side["weekly_used"]
    return left / max(hours_left(side), 1) if left > KEEP_LEFT else 0


def spare(side):
    """Plenty left and the reset is near, so it would be lost."""
    return bool(usable(side) and hours_left(side) <= SPARE_HOURS and 100 - side["weekly_used"] >= SPARE_LEFT)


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
    claude_rate, codex_rate = left_per_hour(claude), left_per_hour(codex)
    if claude_rate == codex_rate:  # both nearly spent, or truly equal
        claude_rate, codex_rate = -claude["weekly_used"], -codex["weekly_used"]
    if codex_rate > claude_rate:
        return "codex", "Codex has more credit left for the time until its reset"
    return "claude", "Claude has as much or more credit left for the time until its reset"


def main():
    claude, codex = read_usage()
    builder, reason = pick(claude, codex)
    checker = "codex" if builder == "claude" else "claude"
    if "--json" in sys.argv:
        print(json.dumps({"claude": claude, "codex": codex, "builder": builder,
                          "checker": checker, "reason": reason,
                          "spare": [n for n, s in (("claude", claude), ("codex", codex)) if spare(s)]}))
        return
    for name, side in (("Claude", claude), ("Codex", codex)):
        if side:
            five = side.get("five_hour_used")
            five_text = f", {float(five):.0f}% of 5-hour" if five is not None else ""
            reset_text = f", resets in {hours_left(side):.0f} h" if side.get("resets_at") else ""
            print(f"{name}: {side['weekly_used']:.0f}% of weekly limit used{five_text}{reset_text} ({age(side['saved_at'])})")
        else:
            print(f"{name}: unknown")
    print(f"Pick: {builder} builds, {checker} checks and designs ({reason}).")
    for name, side in (("Claude", claude), ("Codex", codex)):
        if spare(side):
            print(f"SPARE: {100 - side['weekly_used']:.0f}% of {name}'s week is lost in {hours_left(side):.0f} h. "
                  "Follow \"Spare credit\" in ~/.claude/shared/codex.md.")


if __name__ == "__main__":
    main()
