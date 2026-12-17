#!/usr/bin/env python3
"""Ask the other AI (Codex or Claude) for a read-only opinion and print its answer.

Usage: python3 other_ai.py codex|claude BRIEF [FILE ...] [--image PICTURE ...]
       [--minutes 15] [--effort medium]

BRIEF is a text file holding the question. Each FILE (a diff, a plan) is added to it. Run it from
the project folder, so the other AI can read the code around the change. It can read, not edit.
Repeat --image for each picture.

Exit 0: the answer is on stdout. Anything else means no opinion was given, and stderr says why.
Exit 3 means that AI is not installed here.
"""
import argparse
import fcntl
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import time

SLOTS = 8  # about 9 Codex calls at once made OpenAI refuse them all, and every call hung
SLOT_WAIT_SECONDS = 120
LARGEST_PROMPT = 500_000  # bytes; macOS refuses a command line near 1 MB


def give_up(reason, code=1):
    sys.stderr.write(f"NO SECOND OPINION: {reason}\n")
    sys.exit(code)


def take_slot():
    """Hold one of the shared lock files. The system frees it when this process ends."""
    folder = pathlib.Path(tempfile.gettempdir()) / "other-ai-slots"
    folder.mkdir(exist_ok=True)
    deadline = time.time() + SLOT_WAIT_SECONDS
    while time.time() < deadline:
        for number in range(SLOTS):
            handle = open(folder / f"{number}.lock", "w")
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                handle.close()
        time.sleep(2)
    give_up(f"{SLOTS} other calls stayed busy for {SLOT_WAIT_SECONDS // 60} minutes")


def show_usage_pick():
    """Print who should build and who should check, from both AIs' weekly use, so the caller sees it."""
    script = pathlib.Path.home() / "AI/AI Setup/Scripts/usage-check.py"
    if not script.exists():
        return
    try:
        line = subprocess.run([sys.executable, "-I", str(script), "--pick"], capture_output=True,
                              text=True, timeout=40).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        line = ""
    sys.stderr.write((line or "USAGE UNKNOWN: run usage-check.py --pick again before picking") + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("who", choices=["codex", "claude"])
    parser.add_argument("brief")
    parser.add_argument("files", nargs="*")
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--minutes", type=float, default=15)
    parser.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    options = parser.parse_args()
    show_usage_pick()

    program = shutil.which(options.who)
    if not program:
        give_up(f"{options.who} is not installed here", 3)

    # Attached files go first and the question last, because long material reads better that way.
    parts = []
    for path in options.files + [options.brief]:
        try:
            text = pathlib.Path(path).read_text(errors="replace")
        except OSError as error:
            give_up(f"cannot read {path}: {error.strerror}")
        if not text.strip():
            give_up(f"{path} is empty")
        parts.append(text if path == options.brief else f"--- {path} ---\n{text}\n--- end ---")
    pictures = [pathlib.Path(p).resolve() for p in options.image]
    for picture in pictures:
        if not picture.is_file():
            give_up(f"cannot find the picture {picture}")
    if pictures:
        parts.append("Open each of these pictures and start by saying in one line what it shows:\n"
                     + "\n".join(str(p) for p in pictures))
    prompt = "\n\n".join(parts)
    if len(prompt.encode()) > LARGEST_PROMPT:
        give_up("the brief and files are too big for one call; split them by file")

    if options.who == "codex":
        command = [program, "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
                   "-c", f"model_reasoning_effort={options.effort}"]
        for picture in pictures:
            command += ["--image", str(picture)]
        command += ["--", prompt]
        typed = None
    else:
        # Safe mode leaves out the owner's rules and add-ons, so the reviewer only reviews.
        command = [program, "-p", "--safe-mode", "--no-session-persistence", "--strict-mcp-config",
                   "--effort", options.effort, "--tools", "Read,Grep,Glob"]
        for folder in sorted({str(p.parent) for p in pictures}):
            command += ["--add-dir", folder]
        typed = prompt

    slot = take_slot()
    process = subprocess.Popen(command, text=True, start_new_session=True,
                               stdin=subprocess.DEVNULL if typed is None else subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        answer, errors = process.communicate(typed, timeout=options.minutes * 60)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        give_up(f"{options.who} ran past {options.minutes:g} minutes")
    finally:
        slot.close()
    if process.returncode != 0:
        give_up(f"{options.who} failed: {(errors or answer).strip()[-800:]}")
    if not answer.strip():
        give_up(f"{options.who} returned nothing")
    print(answer.strip())


if __name__ == "__main__":
    main()
