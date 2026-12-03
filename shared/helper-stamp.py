#!/usr/bin/env python3
"""Record when each Claude helper (subagent) starts and stops, so the watchdog can alert on overruns.

Run by the SubagentStart and SubagentStop hooks in ~/.claude/settings.json, with the hook's JSON
on stdin. Start writes ~/.claude/state/helpers/<agent_id>.json (start time, chat, folder); stop
deletes it. `codex-watchdog.py` reads these files every minute, finds the helper's brief in its
transcript to read its `Time limit: N minutes` line, and alerts once a helper runs past it.

Usage: helper-stamp.py start|stop   (always exits 0 and prints {}, so a hook never blocks a helper)
"""
import json
import os
import re
import sys
import time

STAMP_DIR = os.path.expanduser("~/.claude/state/helpers")
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,80}$")


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    agent_id = str(data.get("agent_id") or "")
    if action in ("start", "stop") and SAFE_ID.match(agent_id):
        path = os.path.join(STAMP_DIR, agent_id + ".json")
        if action == "start":
            os.makedirs(STAMP_DIR, exist_ok=True)
            stamp = {"agent_id": agent_id, "started": time.time(),
                     "agent_type": data.get("agent_type"), "session_id": data.get("session_id"),
                     "transcript_path": data.get("transcript_path"), "cwd": data.get("cwd")}
            with open(path + ".tmp", "w") as f:
                json.dump(stamp, f)
            os.replace(path + ".tmp", path)
        else:
            try:
                os.remove(path)
            except FileNotFoundError:
                pass
    print("{}")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a hook must never stop a helper
        print("{}")
