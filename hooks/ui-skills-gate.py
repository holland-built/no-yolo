#!/usr/bin/env python3
"""Make the owner's two UI checkers (better-ui and better-colors) run before any visual edit.

One script, two hook events (registered in settings.json):
  PostToolUse on Skill: when better-ui or better-colors loads, write a marker for this chat.
  PreToolUse on Edit|Write|MultiEdit: a visual edit is denied until both markers exist.

Why: the owner said a skill only helps when it is loaded, and styling done by eye drifted from the
house style (shared/AGENTS.md). A rule in a note is easy to skip; a denied edit is not.

What counts as a visual edit: any .css/.scss/.sass/.less/.html file, and a .tsx/.jsx/.vue/.svelte
file only when the new text carries styling (class names, style props, colours, radius, shadow).
Tests, docs, node_modules, build output and the config folder ~/.claude itself are never blocked (a project's own .claude/worktrees folder is not). This is a guard
against forgetting, not a sandbox.
"""
import json
import os
import re
import sys

CONFIG_DIR = os.path.expanduser("~/.claude") + os.sep
STATE = os.path.join(CONFIG_DIR, "state", "ui-skills")
NEEDED = ("better-ui", "better-colors")
ALWAYS = (".css", ".scss", ".sass", ".less", ".html", ".htm")
MAYBE = (".tsx", ".jsx", ".vue", ".svelte", ".astro")
SKIP = re.compile(r"/node_modules/|/dist/|/\.next/|/build/|\.(test|spec)\.|/__tests__/|/e2e/|/tests?/", re.I)
STYLING = re.compile(r"className|\bclass=|\bstyle=|#[0-9a-fA-F]{3,8}\b|\brounded|\bshadow|radius|\bbg-|\btext-(?!left|right|center)|"
                     r"\bborder\b|\bring-|oklch\(|rgba?\(|hsla?\(", re.I)


def marker(session, skill):
    return os.path.join(STATE, f"{re.sub(r'[^A-Za-z0-9_-]', '', session)}-{skill}")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    session = str(data.get("session_id") or "")
    if not session:
        return
    tool = data.get("tool_name")
    args = data.get("tool_input") or {}
    if data.get("hook_event_name") == "PostToolUse":
        skill = str(args.get("skill") or "").split(":")[-1]
        if tool == "Skill" and skill in NEEDED:
            os.makedirs(STATE, exist_ok=True)
            open(marker(session, skill), "w").close()
        return
    if tool not in ("Edit", "Write", "MultiEdit"):
        return
    path = str(args.get("file_path") or "")
    low = path.lower()
    if SKIP.search(path) or os.path.realpath(path).startswith(CONFIG_DIR):
        return
    if low.endswith(ALWAYS):
        visual = True
    elif low.endswith(MAYBE):
        text = " ".join(str(args.get(k) or "") for k in ("new_string", "content"))
        text += " ".join(str(e.get("new_string") or "") for e in (args.get("edits") or []) if isinstance(e, dict))
        visual = bool(STYLING.search(text))
    else:
        visual = False
    if not visual:
        return
    missing = [s for s in NEEDED if not os.path.exists(marker(session, s))]
    if not missing:
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            "This edit changes how something looks, and the house rule is to run the UI checkers first. "
            f"Load {' and '.join(missing)} with the Skill tool (then the edit goes through), and match "
            "~/.claude/shared/AGENTS.md (Astryx shapes, Apple-Linear colours, Inter, light and dark)."),
    }}))


if __name__ == "__main__":
    main()
