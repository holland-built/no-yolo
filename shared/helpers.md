# Helpers: parallel coding jobs

Read by Claude when `~/.claude/CLAUDE.md` §5 hands coding jobs out. A helper is a Claude
subagent started with the Agent tool and `isolation: "worktree"`, so it works in its own copy of
the repo on its own branch. The main chat starts helpers, answers them, calls Codex, merges their
work and reports to the user. Orca does not coordinate any of this: the user decided on
2026-11-26 that the main chat runs the show between Claude and Codex, so never start Orca workers
(`orca orchestration ...`) or install Orca's skills, even inside the Orca app.

## Before starting

- **Commit this chat's finished changes** (this rule authorises that commit), because each copy
  is cut from a commit and uncommitted edits are missing from every helper's copy.
- **Name the private files each helper needs.** A new copy is a clean checkout, so gitignored
  files (`.env`, `secrets.yaml`, local config) are missing, and a helper without them fails its
  checks or invents values to get past them. List the ones its checks need (`git status
  --ignored --short` shows them) in the brief, with their full path in the main folder, and tell
  the helper to copy them in before it starts. A secret the job must not touch goes in the brief
  as off-limits instead.
- **Up to 8 coding helpers at once; reading helpers have no cap.** The user wants every
  independent part running at once (2026-12-03, "swarm on every request"), and browser tests now
  run on the Proxmox test server instead of the Mac. Each coding helper's copy still loads the Mac
  (the company security scanner reads every new file), so before starting each one check
  `uptime`: load under 28 (twice the 14 cores) and `memory_pressure` not critical. Queue the rest
  while it is over.
- **Pick the builder once per request** (`codex.md`, "Who does which job"). When it names Codex,
  the main chat makes each job's copy as it would for a helper (`git worktree add`) and runs the
  Codex build call in it; Claude helpers do the checks and reviews. The rest of this file applies
  the same way. A follow-up to a Codex builder is a new Codex build call in the same copy carrying
  the finding, and its check list and review come from a Claude helper or Fable instead of
  Codex.
- **Get the check list first** for each job from the side that is not building: Codex, with the
  call in `skills/build/SKILL.md` ("Codex writes the checks before the code exists"), when Claude
  builds; a Claude helper or Fable when Codex builds. Helpers never call Codex themselves, so the
  main chat makes every Codex call and they all wait in the `shared/codex.md` queue.

## Writing each brief

Write the brief in the Agent call's prompt. Every brief starts with the line
`Time limit: N minutes`, N from the table in `codex.md`, because the watchdog reads that exact line
to alert the user when a helper overruns; a brief without it gets 20 minutes. Include this in every
brief: "Record your start time and deadline; before each new command, check the time and keep its
timeout within the time left. At your deadline, stop your background commands and report the work
done, its test results and what remains; do not start another command or retry." This is a self-stop
rule because Claude's local helpers share the main chat's process: the watchdog's stamps have no
separate helper process to kill, and only that chat can call `TaskStop` for its helper. Then it contains:

1. **This opening, word for word:** "You are a helper for one job, working in your own copy of
   the repo. This brief overrides your CLAUDE.md: do not merge, push, tag, release or deploy
   (uploading to the test target named below is the one exception), do not start subagents or Orca workers, do not run Codex, do not install anything, and do not
   edit skill or setup files (anything under `~/.claude/skills`, `~/.agents/skills`,
   `~/.claude/shared`, `CLAUDE.md` or the output style). Commit on your own branch. Print no
   Done or Waiting on you banner; the main chat talks to the user." Helpers load the same
   `CLAUDE.md`, whose §0 says to merge and release, so without this line a helper may ship its
   own work.
2. **The files, and the part of each file** (function, section, element) the job may change.
   On a single-file page, also where its new CSS and JS go: beside that panel's existing code,
   not at the end of the style or script block, because two helpers adding at the same end
   always conflict.
3. **Its own test target** (a test file name on a shared server, a port, an output folder, a
   test database), because separate copies separate the code, not what the code touches: two
   helpers deploying to one test URL overwrite each other. The helper may upload to that target
   and nowhere else; this is the one exception to `CLAUDE.md` §5's rule that subagents never
   publish.
4. **The picked mockup**, when the job changes how a page looks: its file path and the part this
   helper must match, with "screenshot your result at the mockup's size beside the mockup and
   include both in the report; any difference is a bug" (`AGENTS.md` §7).
5. **The checks that prove it done:** the test files for the part it changes, existing tests for
   that code, and Codex's check list, with: "Turn each check a new automated test can prove
   into a test, one at a time, each seen to fail before the code and pass after; where an
   existing test already proves a check, name it instead; show the rest working. Report which
   test or proof covers each check." A list from another model catches what the helper would
   miss in both its code and its tests. Then: "Run tests only for the code you changed; run the
   full suite only when the user asks for it," because repeating the whole suite in every helper
   wastes time.
6. **How to ask:** "When you need anything from the user (a choice, a missing fact, a go-ahead),
   or a permission is refused, stop and report. Put QUESTION: (or BLOCKED: and the refused
   command) in one line, with the options if there are clear ones, just above your helper status
   line. The main chat asks the user and sends you the answer."
7. **The report it ends with:** what it changed, its branch name, its last commit hash, the
   test output, which test or proof covers each check, and what it could not do, then the helper
   status line from the Action First style.
8. **"Done means"**, written by you as the brief's last lines, so the helper is judged against
   criteria set before the work, including "stop and report what you could not find".

Jobs that change the same or neighbouring lines go into one helper's brief as steps in order,
not into two helpers. Jobs that touch parts of a file well apart can go to separate helpers,
because git merges separate parts on its own.

If `pw-remote.sh` stops a test run at its 20-minute limit, rerun with `--last-failed` and split
leftover test files across up to 3 test-server slots, because repeating passed tests wastes the
helper's time. Use about 60 seconds per test (`--timeout=60000`) and `--retries=0`; count failures
across runs, stop after the same test fails twice and report it. Give simultaneous runs separate
output folders so their reports do not overwrite each other; keep the last-run report for
`--last-failed`, and use explicit file lists for the split leftovers. The helper's own deadline
still applies: hand remaining tests to the main chat if there is no time left.

## Starting

Start every helper for the batch in one message: Agent tool, `subagent_type:
"general-purpose"`, `isolation: "worktree"`, `run_in_background: true`. Say in one line which
helper has which job, then take a job yourself or end the turn; a notification arrives when each
helper finishes, so do not poll. Write each helper's name or agent ID (what SendMessage needs), job, branch, copy path and test target into
the chat's handoff notes, because a new chat cannot otherwise find unfinished helpers; it finds
their copies with `git worktree list`.

The user cannot watch a helper the way they watched an Orca tab, so give a one-line update in the
main chat when a helper reports, asks, or fails.

## When a helper reports

- **Stop it once its report is in.** A helper that has reported but still shows "waiting on 1
  shell" gets `TaskStop` straight away, because on 2026-12-04 a reported helper sat "waiting" for an
  hour and the user hates anything stuck. Every brief also says: stop your own background commands
  before your final report.
- **A blocker that would need the user** (a token, a setting, an access change): check the
  helper's stated cause yourself with one command first (for example, call the refused URL from
  the test server), because on 2026-12-04 a helper's untested "needs Cloudflare Access" became a
  token request to the user, and the API was in fact reachable. Ask the user only once the check
  confirms it.
- **A question:** answer it with SendMessage to that helper when the brief or the user's words
  settle it. Otherwise have the referee model pick (`AGENTS.md` §0: the user makes no choices),
  send the pick with SendMessage, and tell the user the pick in one line. Only what physically
  needs the user (a phone setting, a password) goes in the "Waiting on you" block, never the
  AskUserQuestion dialog, because the dialog freezes this chat and on 2026-11-17 three finished
  helpers sat unshipped for over an hour behind one question.
- **Finished work:** if it is not live yet, deploy it first ("Live first, checks after" below).
  Then commit or finish your own current step, so the merge lands on a clean
  tree. Read the diff, merge the helper's branch into yours, and run the tests. Codex's review of
  that diff (or a safety-review subagent's, when Codex is unavailable) runs on each helper's branch
  as it reports, not on the combined branch later, because reviews held until after combining
  sent fixes back to helpers in extra rounds on 2026-12-02. The review gets the brief's check list, names any check or obvious case no test covers, and ends
  with its Set aside list; an uncovered one goes back to the same helper with SendMessage unless
  you decline it in one line with a reason. When several helpers have reported, merge them all
  and run the tests once; if that fails, test branch by branch to find the bad one. A clean merge
  can still break behaviour, so the tests run every time. A merge conflict you resolve yourself.
- **A refused permission (BLOCKED:):** it cannot be relayed, so put it in the "Waiting on you"
  block naming the command and what approving it would allow, or do that step yourself in the
  main chat when it is yours to do.
- **A failed coding job:** send the fix to the same helper with SendMessage, so its copy and
  context are kept. After three failed rounds, stop and tell the user. A reading report that
  falls short follows `CLAUDE.md` §5 instead: ask once more, then do the rest yourself.

**Live first, checks after.** The user wants to try each change themselves the moment it works,
not after the checks (2026-12-03: "immediately go into production before testing so that I can
test it myself"). So as soon as a helper's branch builds and runs, deploy it from that branch
with the project's deploy step, tell the user what to test, and run the checks and the review
while they look. Deploy from a branch that already holds everything live (merge the branch that
went live last into it first), so a second helper's deploy never removes the first one's change,
and note which version was live before, because that is the one a rollback restores. A failed check gets fixed forward on the same branch within its time limit, or
the last good version is redeployed. Merging still waits for our own passing test run and the review
(`CLAUDE.md` §0). Exception: a change that redeploying the old version cannot undo (it migrates or
deletes data, sends messages or emails, spends money, or restarts Home Assistant) goes live only
after its checks and review pass. Do not hold one branch for the others: give each its own
pull request, because the user wants to try each change while other helpers still work. Then tell the user what to
test, in plain everyday words with no code names or file names:

```text
------------------------- Live: test this -------------------------
<what changed, as the user would say it>
Try: <one thing to do, and where, on phone or computer>
```

Helpers never merge their work or deploy it live (their own test target aside): several of them share live files such as
`index.html`, and one owner keeps them from overwriting each other.

## Done

Each helper's copy goes away once its work is merged and tested, because the user wants finished
helpers gone, not piling up as folders: remove it with `git worktree remove <its path>` and
delete its branch with `git branch -d <its branch>`, both run from the main project folder,
never from inside the copy (a removal from inside its own copy on 2026-11-25 left the chat's
folder missing and blocked every tool until the user recreated it). Keep a copy only when its
work was not merged, and name it to the user.

Tell the user about every helper once it is settled, one line each:

```text
<helper>: done and live. Nothing for you.
<helper>: failed <n> times (<why, in plain words>). See the question above.
```

A failed helper's "retry, or drop it" is your call (or the referee's); say the pick in one line.
Then close the turn with the Done or Not done yet banner (Action First rule 12).

Done is every branch live as soon as it ran (after its checks, for the exception under "Live
first, checks after"), then merged once tested, each helper's test target
removed, and every merged helper's copy and branch gone.
