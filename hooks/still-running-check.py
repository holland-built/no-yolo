#!/usr/bin/env python3
"""Stop hook: block a reply that says "Still running:" when nothing is running.

On 2026-12-03 a chat said "Still running: review" for 96 minutes with no reviewer started, and the
user waited. This counts background work started in the chat (background commands and agents)
against the notices that they ended; if the last reply claims something is running and none is,
it is sent back once to start the work or say what is really happening.
"""
import json
import re
import sys

STARTED = re.compile(r"Command running in background with ID: (\w+)|Async agent launched successfully"
                     r"[\s\S]{0,400}?agentId: (\w+)")
RESUMED = re.compile(r'"resumedAgentId":\s*"(\w+)"')
ENDED = re.compile(r"<task-id>(\w+)</task-id>[\s\S]{0,600}?<status>(completed|failed|killed|stopped)</status>")


def text_of(entry):
    msg = entry.get("message") or {}
    content = msg.get("content")
    if isinstance(content, str):
        return content
    parts = []
    for c in content or []:
        if isinstance(c, dict):
            if c.get("type") == "text":
                parts.append(c.get("text", ""))
            elif c.get("type") == "tool_result":
                inner = c.get("content")
                if isinstance(inner, list):
                    parts += [x.get("text", "") for x in inner if isinstance(x, dict)]
                elif isinstance(inner, str):
                    parts.append(inner)
    return "\n".join(parts)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if data.get("stop_hook_active"):
        return
    path = data.get("transcript_path")
    if not path:
        return
    started, ended, last_reply = set(), set(), ""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                t = text_of(entry)
                for a, b in STARTED.findall(t):
                    started.add(a or b)
                for tid in RESUMED.findall(t):
                    started.add(tid)
                    ended.discard(tid)
                for tid, _ in ENDED.findall(t):
                    ended.add(tid)
                if entry.get("type") == "assistant" and t.strip():
                    last_reply = t
    except OSError:
        return
    last_reply = data.get("last_assistant_message") or last_reply
    if "Still running:" not in last_reply:
        return
    if started - ended:
        return
    print(json.dumps({"decision": "block",
                      "reason": "Your reply says \"Still running:\" but no background command or "
                                "agent from this chat is running. Start the work you described now, "
                                "or end with the banner that matches what is really happening."}))


if __name__ == "__main__":
    main()
