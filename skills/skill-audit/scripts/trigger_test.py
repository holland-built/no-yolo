#!/usr/bin/env python3
"""Check which skill Claude loads first for each prompt.

Each prompt runs twice through `claude -p` inside a fresh copy of a small fake web app, and a
third time only when the first two verdicts differ, because two matching verdicts already settle the majority.
A prompt passes when at least 2 runs load one of the skills listed as acceptable.

It tests Claude only and uses the owner's subscription: two or three runs per prompt.
--three forces three runs for every prompt, for when the point is to see how often one flips. Runs
change nothing: hooks, commands, file writes, helpers and connected accounts (mail, calendar) are
all switched off, and each works in a throwaway folder under the system's temporary folder.

Usage:
  python3 trigger_test.py [queries.json] [--only 3,7,9] [--three]
  python3 trigger_test.py [queries.json] --list      show the numbered prompts, run nothing

TRIGGER_MODEL picks a model; without it the runs use the owner's normal one.

queries.json is a list of {"q": "<prompt>", "ok": ["skill", ...]}.
"""
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "trigger-fixture")
MODEL = os.environ.get("TRIGGER_MODEL")
MAX_TOOLS = 6      # give up after this many non-skill tool calls
TIMEOUT = 180      # seconds per run


class LimitHit(Exception):
    pass


NO_RESULT = "no result"  # timed out or crashed, so it says nothing about which skill wins


def first_skill(prompt):
    """Return the first skill loaded, or 'none:<tools used>'."""
    work = tempfile.mkdtemp(prefix="trigger-")
    try:
        return run_once(prompt, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_once(prompt, work):
    shutil.copytree(FIXTURE, work, dirs_exist_ok=True)
    # a git repo, like a real project; without one, Claude treats the folder differently
    subprocess.run(["git", "init", "-q"], cwd=work, check=False)
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    cmd = ["claude", "-p", prompt, *(["--model", MODEL] if MODEL else []),
           "--output-format", "stream-json", "--verbose", "--include-partial-messages",
           "--no-session-persistence", "--strict-mcp-config", "--settings", '{"disableAllHooks": true}', "--permission-mode", "dontAsk",
           "--disallowedTools", "Bash", "Agent", "Workflow", "Artifact", "Write", "Edit", "NotebookEdit"]
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=work, env=env)
    finished = False
    seen, tool, args, buf, t0 = [], None, "", "", time.time()
    try:
        while time.time() - t0 < TIMEOUT:
            ready, _, _ = select.select([p.stdout], [], [], 1)
            if not ready:
                if p.poll() is not None:
                    break
                continue
            chunk = os.read(p.stdout.fileno(), 8192)
            if not chunk:
                break
            buf += chunk.decode("utf-8", "replace")
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                # a usage limit or API error arrives as an error result; the run proves nothing
                if e.get("type") == "result" and e.get("is_error"):
                    raise LimitHit(str(e.get("result"))[:200])
                finished = finished or e.get("type") == "result"
                if e.get("type") != "stream_event":
                    continue
                se = e["event"]
                kind = se.get("type")
                if kind == "content_block_start" and se.get("content_block", {}).get("type") == "tool_use":
                    tool, args = se["content_block"]["name"], ""
                elif kind == "content_block_delta" and tool and se["delta"].get("type") == "input_json_delta":
                    args += se["delta"].get("partial_json", "")
                elif kind == "content_block_stop" and tool:
                    if tool == "Skill":
                        try:
                            return json.loads(args).get("skill", "?").split(":")[-1]
                        except json.JSONDecodeError:
                            return "?"
                    seen.append(tool)
                    tool = None
                    if len(seen) >= MAX_TOOLS:
                        return "none:" + "/".join(seen)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
    if not finished:
        return NO_RESULT
    return "none:" + ("/".join(seen) or "text")


def verdict(result, ok):
    if result == NO_RESULT:
        return NO_RESULT
    return "ok" if result in ok else "miss"


def run_all(jobs, got):
    with ThreadPoolExecutor(6) as ex:
        for (i, _), r in zip(jobs, ex.map(lambda j: first_skill(j[1]["q"]), jobs)):
            got[i].append(r)


def main():
    argv = sys.argv[1:]
    three = "--three" in argv
    argv = [a for a in argv if a != "--three"]
    only = None
    if "--only" in argv:
        i = argv.index("--only")
        only = {int(x) for x in argv[i + 1].split(",")}
        del argv[i:i + 2]
    listing = "--list" in argv
    argv = [a for a in argv if a != "--list"]
    path = argv[0] if argv else os.path.join(HERE, "trigger_queries.json")
    queries = json.load(open(path))
    picked = [(i, q) for i, q in enumerate(queries) if only is None or i in only]
    if listing:
        for i, q in picked:
            print(f"#{i:<2} want {q['ok']}  | {q['q']}")
        return
    got = {i: [] for i, _ in picked}
    try:
        run_all([(i, q) for i, q in picked for _ in range(2)], got)
        # a third run only where the first two verdicts differ, unless --three asks for it everywhere
        again = [(i, q) for i, q in picked
                 if three or len({verdict(g, q["ok"]) for g in got[i]}) > 1]
        run_all(again, got)
    except LimitHit as err:
        print(f"Stopped: usage limit reached ({err}). Results so far are not valid.")
        sys.exit(2)
    passed = unknown = 0
    for i, q in picked:
        ok = sum(g in q["ok"] for g in got[i]) >= 2
        missed = sum(g not in q["ok"] and g != NO_RESULT for g in got[i]) >= 2
        passed += ok
        unknown += not ok and not missed
        print(f"{'PASS' if ok else 'FAIL' if missed else '????'}  #{i:<2} {[g[:16] for g in got[i]]}  want {q['ok']}  | {q['q'][:60]}")
    print(f"\n{passed}/{len(picked)} passed, {unknown} could not be told")


if __name__ == "__main__":
    main()
