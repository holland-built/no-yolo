#!/usr/bin/env python3
"""List the skills Claude Code and Codex can load, and count how often each was used.

Skills inside Codex plugins are not listed; only the plugins' names are.

Read-only: it opens skill files and chat logs and prints JSON. Needs Python 3.11+, nothing to install.

Three counts are kept apart, because they mean different things:
  typed       the owner named it: /skill in Claude, $skill in Codex
  ai_started  the AI loaded it by itself in a chat the owner was in (helpers included)
  scripted    an unattended run loaded it: a test, a script, or one AI calling the other

Usage:
  python3 skill_usage.py [--days N] [--shared DIR] [--logs DIR ...] > usage.json

  --days N      count only the last N days
  --shared DIR  the folder that should hold the real skill files (default ~/.agents/skills)
  --logs DIR    another Claude "projects" folder to read, such as one in a backup
"""
import argparse
import glob
import json
import os
import re
import sys
import tomllib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone

HOME = os.path.expanduser("~")
CLAUDE = f"{HOME}/.claude"
CODEX = f"{HOME}/.codex"
SKILL_FILE = re.compile(r"skills/(?:\.system/)?([A-Za-z0-9_.-]+)/SKILL\.md")
SEARCH = re.compile(r"\b(rg|grep|find|fd|ls|glob)\b")
OPENS = re.compile(r"\b(cat|sed|awk|head|tail|less|bat|nl)\b")
COMMAND = re.compile(r"<command-name>/([A-Za-z0-9_.:-]+)</command-name>")
SLASH = re.compile(r"(?<![\w/.~-])/([A-Za-z][A-Za-z0-9_:-]+)(?![\w/.])")
DOLLAR = re.compile(r"(?<![\w$])\$([A-Za-z][A-Za-z0-9_:-]+)")


def real_folder(folder):
    """Follow a linked folder, or a linked SKILL.md inside a real folder, to where the file really is."""
    return os.path.dirname(os.path.realpath(os.path.join(folder, "SKILL.md")))


def bare(name):
    return name.split(":")[-1]


# ---------- what is installed ----------

def description(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    head = re.match(r"---\n(.*?)\n---", text, re.S)
    found = re.search(r"^description:\s*(.*?)(?=^[A-Za-z][\w-]*:|\Z)", head.group(1) if head else "", re.S | re.M)
    return (" ".join(found.group(1).split()).strip("|>'\" ") if found else ""), len(text.splitlines())


def entry(name, source, folder):
    real = real_folder(folder)
    desc, lines = description(os.path.join(real, "SKILL.md"))
    scripts = [os.path.relpath(f, real) for f in glob.glob(f"{real}/**/*", recursive=True)
               if f.endswith((".py", ".sh", ".js", ".ts", ".mjs"))]
    return {"name": name, "source": source, "path": real, "seen_by": [],
            "description": desc, "skill_md_lines": lines, "scripts": sorted(scripts)[:20]}


def inventory(shared):
    """One entry per real folder, however many links lead to it."""
    by_path, broken = {}, []
    # Codex reads ~/.agents/skills as well as its own folder; Claude reads only its own.
    roots = [(shared, []), (f"{HOME}/.agents/skills", ["codex"]),
             (f"{CODEX}/skills", ["codex"]), (f"{CLAUDE}/skills", ["claude"])]
    for root, tools in roots:
        for folder in sorted(glob.glob(f"{glob.escape(root)}/*")):
            if not os.path.exists(f"{folder}/SKILL.md"):
                if os.path.islink(folder) or os.path.islink(f"{folder}/SKILL.md"):
                    broken.append({"link": folder, "points_to": os.path.realpath(folder)})
                continue
            real = real_folder(folder)
            if real not in by_path:
                by_path[real] = entry(os.path.basename(folder), "personal", folder)
            seen = by_path[real]["seen_by"]
            seen.extend(t for t in tools if t not in seen)
    skills = list(by_path.values())

    shared_real = os.path.realpath(shared)
    places = defaultdict(list)
    for s in skills:
        s["in_shared_folder"] = s["path"].startswith(shared_real + os.sep)
        places[s["name"]].append(s["path"])
    layout = {
        "shared_folder": shared,
        "separate_copies": {n: p for n, p in places.items() if len(p) > 1},
        "real_files_elsewhere": sorted(s["path"] for s in skills if not s["in_shared_folder"]),
        "claude_cannot_see": sorted(s["name"] for s in skills if "claude" not in s["seen_by"]),
        "codex_cannot_see": sorted(s["name"] for s in skills if "codex" not in s["seen_by"]),
    }
    return skills, broken, layout


def plugin_skills():
    """Skills of Claude plugins that are on, and the names of Codex plugins that are on."""
    out = []
    try:
        with open(f"{CLAUDE}/settings.json") as fh:
            enabled = {k for k, v in json.load(fh).get("enabledPlugins", {}).items() if v}
        with open(f"{CLAUDE}/plugins/installed_plugins.json") as fh:
            installed = json.load(fh).get("plugins", {})
    except (OSError, ValueError):
        enabled, installed = set(), {}
    for plugin in sorted(enabled & set(installed)):
        if not installed[plugin]:
            continue
        base = installed[plugin][-1].get("installPath", "")
        for found in sorted(glob.glob(f"{glob.escape(base)}/skills/*/SKILL.md")):
            folder = os.path.dirname(found)
            e = entry(f"{plugin.split('@')[0]}:{os.path.basename(folder)}", f"plugin {plugin}", folder)
            e["seen_by"] = ["claude"]
            out.append(e)
    try:
        with open(f"{CODEX}/config.toml", "rb") as fh:
            codex = sorted(k for k, v in tomllib.load(fh).get("plugins", {}).items() if v.get("enabled", True))
    except (OSError, ValueError):
        codex = []
    return out, codex


# ---------- how it was used ----------

def scan_claude(path):
    """Return (uses, owned). uses: {(skill, kind, day): ids}. owned: Skill calls the owner's words caused."""
    uses, owned = defaultdict(set), set()
    asked, counted = set(), set()  # skills named in, and already counted for, the latest typed message
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return uses, owned
    with fh:
        for line in fh:
            is_call = '"name":"Skill"' in line and '"type":"assistant"' in line
            is_typed = '"type":"user"' in line and '"type":"tool_result"' not in line
            if not (is_call or is_typed):
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            content = (d.get("message") or {}).get("content")
            day, uid = (d.get("timestamp") or "")[:10], d.get("uuid") or line[:80]
            unattended = str(d.get("entrypoint", "")).startswith("sdk")
            if d.get("type") == "user" and not d.get("isMeta") and not d.get("isSidechain"):
                if isinstance(content, list):
                    content = " ".join(c.get("text", "") for c in content
                                       if isinstance(c, dict) and c.get("type") == "text")
                text = (content or "").lstrip()
                if text.startswith("<command-"):
                    names = set(COMMAND.findall(text))
                    for n in names:
                        uses[(n, "scripted" if unattended else "typed", day)].add(uid)
                    asked, counted = names, {bare(n) for n in names}
                elif text and not text.startswith("<"):
                    asked, counted = set(SLASH.findall(text)), set()
            elif d.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if not (isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Skill"):
                        continue
                    name, call = (c.get("input") or {}).get("skill", ""), c.get("id") or uid
                    if not name:
                        continue
                    if unattended:
                        uses[(name, "scripted", day)].add(call)
                    elif d.get("isSidechain"):
                        uses[(name, "ai_started", day)].add(call)
                    elif bare(name) in counted:
                        owned.add(call)  # the same typed command, loading
                    elif bare(name) in {bare(a) for a in asked}:
                        uses[(name, "typed", day)].add(call)
                        counted.add(bare(name))
                        owned.add(call)
                    else:
                        uses[(name, "ai_started", day)].add(call)
    return uses, owned


def scan_codex(path):
    uses, kind_of_chat = defaultdict(set), "ai_started"
    asked = set()
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return uses, set()
    with fh:
        for line in fh:
            if not any(w in line for w in ("SKILL.md", '"session_meta"', '"user_message"')):
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            p, day = d.get("payload") or {}, (d.get("timestamp") or "")[:10]
            if d.get("type") == "session_meta":
                if p.get("originator") == "codex_exec" or p.get("source") in ("exec", "mcp"):
                    kind_of_chat = "scripted"
            elif p.get("type") == "user_message" and kind_of_chat != "scripted":
                asked = set(DOLLAR.findall(str(p.get("message", ""))))
                for n in asked:
                    uses[(n, "typed", day)].add(f"{path}:{d.get('timestamp')}")
            elif p.get("type") in ("function_call", "custom_tool_call", "local_shell_call"):
                args = json.dumps(p.get("arguments") or p.get("input") or p.get("action") or "")
                # a search that mentions SKILL.md is not a use, unless the same call also opens a file
                if SEARCH.search(args) and not OPENS.search(args):
                    continue
                for n in set(SKILL_FILE.findall(args)) - asked:
                    uses[(n, kind_of_chat, day)].add(p.get("call_id") or p.get("id") or line[:80])
    return uses, set()


def typed_history(path):
    """Skills named in Claude's own list of typed prompts, which goes back further than the chat logs."""
    uses = defaultdict(set)
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return uses
    with fh:
        for line in fh:
            try:
                d = json.loads(line)
                day = datetime.fromtimestamp(d["timestamp"] / 1000, timezone.utc).strftime("%Y-%m-%d")
            except (ValueError, KeyError, TypeError):
                continue
            for n in set(SLASH.findall(str(d.get("display", "")))):
                uses[(n, "typed", day)].add((d["timestamp"], str(d["display"])))
    return uses


def add_history(counts, history):
    """Chat logs expire and the history file can be newer than them, so keep the larger count per day."""
    for skill, days in history.items():
        for key, n in days.items():
            counts[skill][key] = max(counts[skill][key], n)


def merge(results, since):
    total, owned = defaultdict(set), set()
    for uses, mine in results:
        owned |= mine
        for key, ids in uses.items():
            if key[2] >= since:
                total[key] |= ids
    out = defaultdict(lambda: defaultdict(int))
    for (skill, kind, day), ids in total.items():
        n = len(ids if kind == "typed" else ids - owned)  # a copied chat must not count twice
        if n:
            out[skill][(kind, day)] += n
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int)
    ap.add_argument("--shared", default=f"{HOME}/.agents/skills")
    ap.add_argument("--logs", action="append", default=[])
    a = ap.parse_args()
    since = (datetime.now(timezone.utc) - timedelta(days=a.days)).strftime("%Y-%m-%d") if a.days else ""

    folders = [f"{CLAUDE}/projects", *map(os.path.expanduser, a.logs)]
    claude_logs = [f for r in folders for f in glob.glob(f"{glob.escape(r)}/**/*.jsonl", recursive=True)]
    codex_logs = glob.glob(f"{CODEX}/sessions/**/*.jsonl", recursive=True)
    with ProcessPoolExecutor() as ex:
        claude = merge(ex.map(scan_claude, claude_logs, chunksize=10), since)
        codex = merge(ex.map(scan_codex, codex_logs, chunksize=10), since)

    # history.jsonl sits beside each "projects" folder; the same prompt in two copies counts once
    histories = [typed_history(os.path.join(os.path.dirname(f.rstrip("/")), "history.jsonl")) for f in folders]
    add_history(claude, merge([(h, set()) for h in histories], since))

    skills, broken, layout = inventory(os.path.expanduser(a.shared))
    plugins, codex_plugins = plugin_skills()
    personal = {s["name"] for s in skills}
    skills += plugins
    known = {s["name"] for s in skills} | {bare(s["name"]) for s in skills}
    all_days = {"typed": set(), "ai_started": set(), "scripted": set()}
    for s in skills:
        short = bare(s["name"])
        # a plugin skill's bare name counts only when no personal skill shares it
        keys = {s["name"]} | ({short} if short not in personal else set())
        totals, days = defaultdict(int), defaultdict(int)
        for tool, counts in (("claude", claude), ("codex", codex)):
            for k in keys:
                for (kind, day), n in counts.get(k, {}).items():
                    totals[kind] += n
                    all_days[kind].add(day)
                    totals[tool] += n
                    if kind != "scripted":
                        days[day] += n
        s["typed"], s["ai_started"], s["scripted"] = totals["typed"], totals["ai_started"], totals["scripted"]
        s["in_claude"], s["in_codex"] = totals["claude"], totals["codex"]
        s["last_used"] = max(days, default=None)
        s["uses_by_day"] = dict(sorted(days.items()))
    json.dump({
        "period": {**{k: [min(v, default=None), max(v, default=None)] for k, v in all_days.items()},
                   "claude_logs": len(claude_logs), "codex_logs": len(codex_logs)},
        "layout": layout, "broken_links": broken, "codex_plugins_on": codex_plugins,
        "used_but_not_installed": sorted((set(claude) | set(codex)) - known)[:80],
        "skills": sorted(skills, key=lambda s: -(s["typed"] + s["ai_started"])),
    }, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
