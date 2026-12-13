#!/usr/bin/env python3
"""Tell a chat, once per weekly reset, that a plan has credit about to be lost.

UserPromptSubmit hook: adds one note to the chat when Claude or Codex has spare credit
(shared/usage-pick.py decides). What to do with it is in shared/codex.md, "Spare credit".

  python3 -I spare-credit.py claim <chat id>

lets one chat at a time take the extra work, so several open chats don't all start the same audits.
"""
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

USAGE_PICK = Path(__file__).resolve().parents[1] / "shared/usage-pick.py"
STATE = os.path.expanduser("~/.claude/state/spare-credit")
SAME_RESET = 12 * 3600  # the reported reset time can move a little; a new week moves it by days

_spec = importlib.util.spec_from_file_location("usage_pick", USAGE_PICK)
usage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(usage)
read_usage = usage.read_usage


def spare_sides():
    claude, codex = read_usage()
    return [(name, side) for name, side in (("Claude", claude), ("Codex", codex)) if usage.spare(side)]


def told(name, side, chat):
    """Record that this chat heard about this reset. True when it already had."""
    os.makedirs(STATE, exist_ok=True)
    who = hashlib.sha256(chat.encode()).hexdigest()[:16]
    path = os.path.join(STATE, f"told-{name.lower()}-{who}")
    try:
        with open(path) as f:
            before = float(f.read())
    except (OSError, ValueError):
        before = 0
    if abs(before - side["resets_at"]) < SAME_RESET:
        return True
    with open(path, "w") as f:
        f.write(str(side["resets_at"]))
    return False


def message(chat):
    new = [(n, s) for n, s in spare_sides() if not told(n, s, chat)]
    if not new:
        return None
    facts = " ".join(
        f"{name} has {100 - side['weekly_used']:.0f}% of its week left and loses it at "
        f"{time.strftime('%-I:%M %p on %A', time.localtime(side['resets_at']))}." for name, side in new)
    return (f"SPARE CREDIT: {facts} Do the user's request first, then follow \"Spare credit\" in "
            f"~/.claude/shared/codex.md. This chat's id for the claim command is {chat}.")


def claim(chat):
    """(True, chat) when this chat has the extra work, (False, owner) when another has it,
    (None, "") when nothing is spare. One claim covers both plans and lasts until the reset."""
    sides = spare_sides()
    if not sides:
        return None, ""
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, "claim"), "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # two chats asking at once take turns
        f.seek(0)
        try:
            now_held = json.loads(f.read())
            owner, until = str(now_held["owner"]), float(now_held["until"])
        except (ValueError, KeyError, TypeError):
            owner, until = "", 0
        if owner and until > time.time():
            return owner == chat, owner
        f.truncate(0)
        json.dump({"owner": chat, "until": max(side["resets_at"] for _, side in sides)}, f)
        return True, chat


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "claim":
        got, owner = claim(sys.argv[2])
        print("nothing spare now" if got is None else "yours" if got
              else f"already taken by chat {owner}")
        return
    try:
        data = json.load(sys.stdin)
        note = message(str(data.get("session_id") or "unknown"))
    except Exception:  # a broken reading must never hold up the user's message
        return
    if note:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": note}}))


if __name__ == "__main__":
    main()
