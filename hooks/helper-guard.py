#!/usr/bin/env python3
"""Keep Claude builders off a nearly spent plan when Codex has room.

Read usage-pick.py from this installation. Missing, failed or >24-hour-old readings
allow the Agent call; this guard must not strand a chat on an unknown usage number.
"""
import json
import math
from pathlib import Path
import subprocess
import sys
import time

USAGE_PICK = Path(__file__).resolve().parents[1] / "shared/usage-pick.py"
MAX_AGE_SECONDS = 24 * 60 * 60
LIMIT = 90


def read_usage():
    result = subprocess.run(
        [sys.executable, "-I", str(USAGE_PICK), "--json"],
        capture_output=True, text=True, check=True, timeout=5,
    )
    return json.loads(result.stdout)


def valid_side(side, now):
    if not isinstance(side, dict):
        return False
    try:
        week = float(side["weekly_used"])
        saved_at = float(side["saved_at"])
        return (math.isfinite(week) and week >= 0 and math.isfinite(saved_at)
                and 0 <= now - saved_at <= MAX_AGE_SECONDS)
    except (KeyError, TypeError, ValueError, OverflowError):
        return False


def main():
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict) or data.get("tool_name") != "Agent":
            return
        tool_input = data.get("tool_input")
        if not isinstance(tool_input, dict):
            return
        # Haiku/Fable agents, including Explore and Plan, are readers/referees,
        # not builders. Exempt these models for every subagent_type.
        if tool_input.get("model") in ("haiku", "fable"):
            return
        # Explore agents are read-only search, so they never build.
        if tool_input.get("subagent_type") == "Explore":
            return
        usage = read_usage()
        if not isinstance(usage, dict):
            return
        claude, codex = usage.get("claude"), usage.get("codex")
        now = time.time()
        if not (valid_side(claude, now) and valid_side(codex, now)):
            return
        # >=100% (overage) is included in >=90%; do not rely on the builder pick,
        # which can prefer Codex even when Claude is nowhere near its limit.
        if float(claude["weekly_used"]) < LIMIT or float(codex["weekly_used"]) >= LIMIT:
            return
        five = codex.get("five_hour_used")
        if five is not None:
            five = float(five)
            if not math.isfinite(five) or not 0 <= five < LIMIT:
                return
        reason = (
            f"Claude has used {float(claude['weekly_used']):g}% of its weekly limit "
            f"and Codex {float(codex['weekly_used']):g}%. "
            "Use the Codex build command from ~/.claude/shared/codex.md in the helper's copy "
            "(--sandbox workspace-write -C <copy>, with CODEX_TIME_LIMIT_MINUTES set). "
            "Haiku and Fable readers/referees are still allowed."
        )
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))
    except (OSError, ValueError, TypeError, OverflowError, subprocess.SubprocessError):
        return  # A failed usage read must allow the helper.


if __name__ == "__main__":
    main()
