# Calling Codex and Fable

Read by Claude when `~/.claude/CLAUDE.md` §6 sends it here: before calling Codex or Fable, and at
the start of a big job. Skills point here instead of copying these commands, so a model change
means editing one file.

## Who does which job

Run `python3 -I ~/.claude/shared/usage-pick.py` when a job starts. It names a builder: the side with
more weekly credit left for the hours until its reset builds, and the other checks, reviews and
designs. Credit left at a reset is lost, so a side with 35% that resets tonight builds before a side
with 100% that lasts all week (the user, 2026-12-12). A line starting `SPARE:` means "Spare credit"
below applies. This table is the one place for model, effort and time limit; skills point here.

| Job | Who | Effort | Time limit (min) |
|---|---|---|---|
| Build, when the pick is Claude | Claude helper in its own copy (`helpers.md`), session model | session default | small fix 20, normal 25, new server piece 35 |
| Build, when the pick is Codex | `gpt-6-astra`, command below with `--sandbox workspace-write -C <copy>` and `CODEX_TIME_LIMIT_MINUTES` set | xhigh | same as above |
| Check list before building, final diff review, routine second opinion | the side that is not building: `gpt-6.1-sol` (command below) when Claude builds; a Claude helper when Codex builds | medium | 15 |
| Design, thinking a problem through, big-job plan, referee for any choice | Fable: Agent tool, `subagent_type: "Plan"`, `model: "fable"` (this rule authorises it) | medium; low for a step check | 15 |
| Structure, speed, computer use, spreadsheets; second big-job planner | `gpt-6-astra` | xhigh | 15 |
| Read and report (search, list, count, check a fact) | Haiku: Agent tool, `model: "haiku"`; a stronger model checks its result; never work that writes or unclear work, because a cheaper model guesses at a gap instead of asking | low | 10 |
| Research or diagnosis | either side, the one not building | medium | 15 |

Fable referees and designs whichever side builds, because the referee must not be one of the two
sides. Every brief, Claude or Codex, carries its limit as a line `Time limit: N minutes`. The watchdog
(below) alerts on the Mac and the phone when a helper runs past it, and the main chat stops waiting
on that helper and carries on with the rest.

Treat models as colleagues matched to roles, not a ranking.

```bash
python3 -I ~/.claude/shared/codex-exec.py --skip-git-repo-check --sandbox read-only \
  -c model=gpt-6.1-sol -c model_reasoning_effort=medium "<the prompt>"
```

`codex-exec.py` runs `codex exec --ephemeral` with no input attached, through a queue that lets at
most 8 Codex calls run at once across every chat on this Mac (raised from 3 by the user on 2026-12-03; a timeout or full queue posts a Mac notification), gives up after 2 minutes waiting for
a slot, and stops a call after 15 minutes. The wait is short because a full queue almost always
means OpenAI is throttling, and on 2026-12-02 four 20-minute waits all ended in failure anyway.
Call Codex only this way: about 9 chats calling at once drew OpenAI's "429 Too Many Requests" on
2026-11-25 and every call hung, and `--ephemeral` keeps one-off reviews out of the Codex app's
list, which had filled with thousands. A call that waits prints "Codex queue: … waiting", which is
normal. `--skip-git-repo-check` is required outside a git repo. **Empty output, `CODEX TIMED OUT`
or `CODEX QUEUE FULL` means it failed**:
report that, not a pass. `codex debug models` lists the Codex models that exist now
(`~/.codex/models_cache.json` has been wrong before).

When a prompt carries long material (a document, log or transcript), put the material first and
the instructions and question last. Anthropic reports up to 30% better answers in its tests with
the question at the end. When the answer must rest on the material, ask for the exact supporting
quotes first, so each claim can be checked against the source.

When the shape of a thing is undecided, run the same brief past two models. Where they differ is
what you had not decided.

## Spare credit

Applies when `usage-pick.py` prints `SPARE:`, or the `spare-credit` hook puts the same note in the chat:
a plan has at least 15% of its week left and resets within 24 hours. The user wants that credit spent on
useful work instead of lost: "do things that need to be done and/or go all in on fixing, auditing, or
find something to do" (2026-12-12). This section is the standing go-ahead for everything in it.

**The user's own request comes first, done with more.** Until the reset, work on the spare side runs one
step up, because the usual reason to hold back is saving credit: Claude builders and auditors may use
`model: "fable"` for the hard jobs (run `usage-pick.py` before each one and start none once 10% is left,
because `helper-guard.py` does not stop Fable), Codex reviews run at `high`, every independent part gets its own
helper, and a risky change gets a second reviewer. The helper and queue limits still hold, since they
protect the Mac and avoid throttling.

**Then take the extra work, in one chat only.** Run
`python3 -I ~/.claude/hooks/spare-credit.py claim <chat id>`. `yours` means this chat does the extra work.
Any other answer means leave it, because several chats starting the same audits would clash. Tell the user
in one line what is starting. Work down this list while credit lasts:

1. **Unfinished work the user already asked for:** open boxes in `~/AI/tasks.md`, then open pull requests,
   issues, `checklist.json` steps and handoff notes in projects changed in the last two weeks. Skip anything
   parked, waiting on the user, or being worked on in another chat (`ListAgents`, recent commits, uncommitted
   files).
2. **Bug hunts** on the projects changed most recently: one read-only auditor each, on a clean snapshot of
   the live branch. Each finding needs a file and line, the exact steps and how it was proved.
3. **Fixes** for the findings you have confirmed yourself, worst first, through the normal pull request, tests
   and review.
4. **Setup care** when nothing above is left: `/skill-audit`, or dead links and stale claims in the Obsidian
   notes, as a report.

Extra work stays with faults and unfinished jobs. A new feature, a redesign, a change to prices or access
rules, or anything that messages people or restarts something at home goes in the report as an idea, because
the user did not ask for it and would have to undo it. The last 10% stays unspent, so the user can still
chat before the reset.

Done: each started job is merged or written down with what is left, no helper is still running, and the
user has one short table of what was fixed, what was found and what needs them.

## Effort

`medium` is the default, never `max`. Astra is the exception: it runs at `xhigh` for every job except
the narrow step check (low), because the owner said on 2026-12-03 "use astra xhigh" for the work to come. Reach for a sharper prompt before more effort; the Codex
plugin's own advice is to tighten the prompt and the checks first. Go to `high` once, and only
when a tightened prompt has also stalled (the same call failing twice, or two fixes in a row
leaving the tests red) on a hard bug or a design that would be costly to undo, because routine
work gains nothing and a thin spec at high effort over-builds. A denied permission, an empty
search or a missing network is a blocker to clear, not a reason for more effort.

`/codex:review` takes `--model` but silently discards `--effort` (it runs at whatever
`config.toml` says). `codex exec` and `/codex:rescue` carry both. The Stop gate carries neither.

## Time limits

The owner does not want to wait all day, so every call and every helper gets a hard limit from the
table above. Codex calls stop at `CODEX_TIME_LIMIT_MINUTES` (default 15); Claude helpers must stop
themselves at their brief's deadline (`helpers.md`, "Writing each brief"). The watchdog cannot
stop an in-process helper from outside its chat, so it alerts the main chat to use `TaskStop` if
the helper overruns. From a finding to live is about 45 minutes. A builder
that runs out of time leaves its work uncommitted: commit what passes its tests, ship that, and give
the rest to a fresh builder (2026-12-03: the media builder hit 15 minutes with the code done).

## Big jobs: plan, check, review

On a job of more than about five steps or an hour, a mistake found at the end costs the most, so
three models look at it at different points:

| When | Who | Effort | Job |
|---|---|---|---|
| Before any work | Fable (medium) and Astra (xhigh), briefed separately | as named | Each returns its own plan; where they differ is what is still undecided |
| After each major step | Fable or Astra, taking turns | low | One narrow question, below |
| After the last change | the reviewer | medium | Review the final diff |

The step check works at low effort only because the question is narrow: give the plan and what
this step changed, and ask "Is anything off-plan or broken? Answer yes or no, then one line." A
broad "review everything" at low effort comes back as a confident pass that means little. Check a
yes against the code before acting on it; empty output is a failed check. A step check never
replaces the final review.

**A big job keeps its step list in `checklist.json`,** beside `PLAN.md`: one entry per step with
`step`, `check` (the command or observation that proves it) and `passes`, which starts `false`.
Change `passes` to `true` only after that step's check has run and passed, and change nothing else
in the entry. A fresh session trusts this file, and Anthropic reports from its own experiments,
without a benchmark, that models are less likely to wrongly rewrite JSON than Markdown. `PLAN.md`
keeps the goal and decisions, so the steps live in one place.

**A big job that gathers information runs in two stages.** Start with short, broad searches and
list the options before comparing the best few, because detailed reading too early can miss a
better choice. One helper finds material up to a set limit, such as the top 50, and writes what
it kept and what it learned to a short file. A fresh helper starts from that file and improves only those items. Without the limit and the file, a long
run keeps collecting or repeats work, and what it learned never reaches the next helper. Done means
the second stage's result covers every kept item, each with its evidence.

## When it hangs

`/codex:status`, then `/codex:cancel`, then carry on. Two hangs on one task: stop conferring for
that task.

`shared/codex-watchdog.py` runs every minute (launchd `local.codex-watchdog`). It alerts on the Mac
and the phone (`shared/alert.py`, through Home Assistant) when a Codex job passes 40 minutes (above the longest build limit), OpenAI
answers "429 Too Many Requests", or a Claude helper passes its `Time limit:` line (20 minutes when the
brief has none; `shared/helper-stamp.py`, run by the SubagentStart and SubagentStop hooks, records
each helper's start). It stops a read-only `codex exec` at 30 minutes, which reaches the caller as
empty output. Its log is `~/.claude/state/codex-watchdog.log`.

`shared/codex-review-cleanup.py` runs Sundays at noon (launchd `local.codex-review-cleanup`) and
archives Stop gate reviews, one-off `codex exec` calls and auto-review side sessions older than 7 days with `codex archive`, so the Codex app's list
does not fill up again. Log: `~/.claude/state/codex-review-cleanup.log`.

The Stop gate reviews only replies that changed files, through a local patch in the plugin's
`stop-review-gate-hook.mjs` (`lastTurnChangedFiles`), and skips when 2 reviews already run in
other chats (`runningStopReviews`), because bursts of reviews lined up with the 429s. A plugin
update replaces that file; the watchdog then notifies, and both functions need copying back.
