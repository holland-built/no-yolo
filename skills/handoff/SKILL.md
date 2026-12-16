---
name: handoff
description: "Use when a session is getting long, running out of context or ending unfinished, or the user types /handoff (or $handoff in Codex), says hand off, write this up, or pick this up tomorrow. Writes the session down so a fresh one can carry on."
---

# handoff

Write a file that lets a fresh session resume the unfinished job from saved decisions and
evidence, because the user should not have to reconstruct the conversation. It is ready when the
next action, its prerequisites and the current work state can be found in the file and its sources.

## What it is for

Context runs out mid-job and the next session starts blind. The user then re-explains what was
already explained, usually badly, because the session was the one holding the detail. The
handoff is what stops that — it is written for an agent to act on, not for a human to admire.

## The constraints

**Write what cannot be re-derived, and skip what can.** The next session can read the code,
run `git log`, and list a directory. It cannot know what was tried and abandoned, which of two
readings of the request won, what broke and why, or what the user said was wanted when
correcting you. That is the whole value.

**Point at evidence, do not summarise it.** Real paths, real commands, real commit hashes, the
exact file and line. A handoff that paraphrases its sources sends the next session hunting.
When the real path cannot be checked, give the usual path only if known, mark it not confirmed and require checking before use, so a useful lead cannot be mistaken for evidence.

**Say what is decided and what is still open, separately.** The most expensive failure here is
a reopened decision — the next session re-litigates something already settled, and the user
pays for the same conversation twice. Anything the user decided goes under a heading that says
so.

**Say what already bit you.** Record every wrong turn this session took, one line each, phrased so
the next session avoids it rather than repeating it. This is the section that earns the file.

**Label anything you did not check yourself.** The next session builds on this file, so a
guess stated as fact compounds.

**Record where the code stood.** The branch, the last commit hash, and any uncommitted files,
because the next session can see the code as it is then but not as it was when you wrote this.
With that line it can tell whether someone changed things in between, and it names the version
the Proven entries are compared against.

**Carry the Proven list.** Copy the project's `## Proven` list (check | result | commit or
version | date) into the handoff, with any check this session passed added, because a fresh
session otherwise re-runs work already proven. With each entry note any uncommitted edits,
settings, dependencies or test data it ran with, because the same commit with different inputs can
give a false pass. The next session compares the files and inputs each check covers: an entry that
matches carries over, and a changed file, a risky change, a new symptom or a match it cannot show
means re-run. Its reply says which passes were carried over.
For work on machines rather than code, also record the host or container, files touched and
settings left changed beside each entry, because those are what the next session compares.

Name any risk the next action carries under the project's "what would cause real harm" rules and how to limit it, because saved decisions alone do not protect the next run.

**Say what is still running or waiting.** Any background job, helper or test run this session
started, and anything paused for the owner's answer, who
or what owns it, and how to check it, so the next session does not start a second copy.

**Name the skills to load.** A "Skills to load" line lists each skill the next session should
load before it starts (such as `build`, `fix` or `writing`), with why each fits, because a
fresh session picks skills from the paste alone and otherwise starts the job without them.
Loading means using the Skill tool in Claude Code or opening the skill's `SKILL.md` in Codex;
another harness can read that file directly.

**Keep secrets out of the handoff.** Not the value, not a redacted version, not "the one in X".
Name the file that holds it and stop. Anything typed into a prompt once lives in the session
log, and a handoff is exactly the kind of file that would copy it somewhere new.

## Where it goes

Match the topic against the group and project `AGENTS.md` files under `~/AI` before choosing a folder, including the group page itself; `~/AI/Home/AGENTS.md` can cover servers and DNS. Use Research only when none match, because a project need not have a code repository or a matching folder name.

`handoff-<topic>-<YYYY-MM-DD-HHMM>.md` in the project folder, or in a shared notes folder when there
is no project. A name per topic and time keeps two chats in one project from overwriting each
other's handoff. Some projects are public, so check that git ignores the file (`git check-ignore`)
before writing it there, and if it does not, put it in the project's notes folder outside git. Include at the top: the date, what was being attempted, and where it
stopped.

**Then save a copy in Obsidian.** Write the same text to `Memory/Handoffs/<topic>-<YYYY-MM-DD>.md`
through the `obsidian` MCP server, because the user reads notes from the phone and the browser, where
a file on the Mac is out of reach. The file above stays the one the paste block points at. If the
`obsidian` server is not connected, report that in one short clause and carry on; the handoff is still complete.

## Then print the paste block

The chat reply is the file path, any one-line flag and the paste block; do not repeat the file or the saving process, because the next session gets the detail from the file.

The user starts the next session by pasting, so end by printing exactly this in the chat. Only the
reply's end marker comes after it, outside the copy lines:

```
────────── COPY FROM HERE ──────────

Read <absolute path to the handoff file> in full before doing anything.

<one sentence: what this is and what you are picking up>

<one sentence: the single most important thing not to repeat>

────────── COPY TO HERE ──────────
```

Keep it to those three lines. The file carries the detail; the paste block only has to get the
next session to open it. Use the absolute path — a relative one breaks the moment the next
session starts somewhere else.

## Done

Done is a file that a session with no memory of this one could act on without asking the user a single question.
Its checked paths resolve, unconfirmed paths are labelled, the recorded code or machine state matches, and the file is outside git or ignored.
