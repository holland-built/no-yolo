---
name: build
description: "Use when the owner says build, build it, make, add, or wants a feature, page, toggle, setting, script or app that does not exist yet, including small additions that look like a few lines. Settles what it should do, builds it, has a different AI check it, and shows it working. Not for something that broke or runs slow (fix), an existing page that looks or behaves wrong (improve), or only asking what something should look like (site-design)."
---

# build

Build the requested capability so the owner can use it where it belongs. The owner works alone,
is not a programmer, and finds out what is wanted by looking at something, not by writing a spec.
An early working version lets the owner steer; checks against the request and a run after the last
change establish that the finished thing works.

"Can we build X?" gets an answer: yes or no, why, and what it takes. "Let's talk" or "don't code"
means nothing is built until the owner says go, because discussing a possibility is not a request
to build it. A pick from choices you showed counts as that go.

Load a named skill (Claude: Skill tool; Codex: open its `SKILL.md`), so the same instructions work in either setup.

Find the project first: its folder in `~/AI`, then Obsidian `Home/Apps and servers` for its address and where it runs. Ask for the missing location only if neither settles it, because a missing folder is not proof the project is absent.

Look up every app or server the request names in the owner's Obsidian `Home/Apps and servers` notes before asking about it, because the notes may already settle where it runs and what it does.

## Who decides

**The owner picks looks. You decide the rest.** For anything that is not a look, find the facts
yourself, take the best option, and say the pick in one line so the owner can change it. Best means
the best result, not the quickest to build. A menu of technical choices only a programmer could
judge stops the work and helps nobody.

Some steps wait for the owner's clear yes, because they cannot be undone: deleting data for good,
sending a message to a person they did not already ask you to send, spending money, and any restart the global rules or the project's
own page reserve for the owner. Ask early, and carry on with every part that does not depend on it.

## Only when a screen changes

Skip this section for a script-only build, because there is no screen to judge.

**A change to how something looks goes to `site-design` first.** It shows the owner several pictures
side by side, the recommended one first with its reason, and the owner picks, because the owner
judges by looking. No AI picks for the owner. Build the parts that do not depend on the look while waiting.

No pictures are needed when nothing the owner sees changes, or when a fix restores a look already
picked. For one new button or switch, the pictures can be quick: the real page with the new part in
place.

**The picked picture is the spec.** Before calling it done, take a screenshot of the finished
screen at the picture's size and put the two side by side. A difference in layout, order, size,
spacing, colour or which controls appear is a bug to fix, because the owner has picked pictures before and then been given something else. Real data in place of sample text is expected. A look the
picture does not settle goes back to `site-design`; it is not invented in code.

Once a new page runs, run `better-interface` on it and fix the serious findings, unless
`site-design` already did. Those are the layout and accessibility faults nobody notices until a
reader hits one. If a fix would change the picked look, show the owner instead of changing it.

**Web pages.** Models write old patterns from training, which adds code the browser now does for
free. Before writing a dialog, form, table, layout or animation, look up the current way. The
setting stays on, and app and customer names stay out of the search, because the tool otherwise
reports searches to Google. If the lookup cannot run, carry on so an unavailable guide does not
block the requested work.

```bash
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 search "<2-5 word capability>"
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 retrieve "<id>"
```

**A brand-new web app builds its parts with Astryx**, the owner's choice for how parts are built and
spaced. The look comes from the picked picture, not from Astryx's default theme. The script picks
the newest release at least a week old, because Astryx ships often and a fresh release can break.
It needs React 19 or later.
`<this skill>` is the folder this page is in.

```bash
V=$(python3 "<this skill>/scripts/astryx-version.py")
npm install --save-exact --ignore-scripts @astryxdesign/core@$V @astryxdesign/theme-neutral@$V @stylexjs/stylex
npm install -D --save-exact --ignore-scripts @astryxdesign/cli@$V
npx astryx init
```

Read a part's guide with `npx astryx component <Name>` before using it, so the code follows its
supported use. An existing app keeps its parts, because Astryx's theme has changed the fonts and
colours of parts it was not used on.

## Check the size first

The check fits the size of the change. Small changes here have waited hours on full test runs, and
big ones have gone out with nobody looking.

| Size | Before building | After the last change |
|---|---|---|
| One line or a wording change | Nothing | Try it where it runs |
| Throwaway: nothing depends on it, it will not be kept, and being wrong costs only time | Nothing. Say "fast lane" and show a rough version | Run it |
| Normal (also anything throwaway that will be kept after all) | Goal and finish line in `PLAN.md` | Tests for the parts it touches, then the other AI checks the change |
| Big (about an hour or more), or risky at any size | The other AI attacks the plan and lists the checks | The same, plus a check after each major or risky step, and the full test set once at the end |

Risky means it can lose data, touches permissions (who can get in), touches shared code such as a
part every screen shares, fixes a fault that came back, or takes a path the tests cannot see. A
70-line change that decides what gets removed is risky. Risk overrides size: a risky one-line or
throwaway change still gets the other AI's check and the full test set, because one line can still lose
data or open access.

Before a release that other people download, the release needs a full run that matches it. One
already done stands when the release is identical: no change to files, settings, dependencies or test
data, so a merge that changes none of them needs no new run. When the release differs, re-check
everything the differences could affect; a risky or shared difference, or a new symptom, gets a new
full run.
Between fix rounds, rerun only what failed and what the fix touched.

Quick checks run before slow ones, so a cheap failure shows up before a long run. When a change
renames a label or moves a control, search the tests for the old words and fix them before any wide
run, because stale tests have failed wide runs one at a time.

After a disrupted test run, keep a finished group only when its pass is recorded, the version and
setup match, and it is shown not to share state, such as a test database, with the rest. Rerun the
failed, unrun and unproven groups. If isolation or setup cannot be shown, restart that run, because a
pass saved from a broken setup proves nothing. Read a log's totals and first distinct errors before the whole log, and take a new screenshot only after
the state changed, because a repeat that shows nothing new only costs time.

## A different AI checks it

Use the other AI for review (Codex when Claude built, Claude when Codex built), because the
builder's blind spots can affect both code and tests. A helper of the same AI does not count.

[other-ai.md](other-ai.md) has the command, the questions to ask and how to treat the findings. Read
it before the first check of a job.

If the other AI is missing, or its one retry fails, report "Not checked by a second AI, because ...",
use a fresh helper of your own if available, and carry on. A missing review cannot count as approval.

**When genuinely different approaches remain open**, compare independent proposals against the
owner's must-haves and the outcomes that matter, such as "works without a network". Use the owner's own words for any they gave. Record your
proposal before asking the other AI for one without showing it yours, so neither copies the other.
Take the one that meets the must-haves, then the one that wins more of the rest, and say the pick and reason in one line before building.
An already settled approach or picked picture needs no new contest.

## The plan

Write `PLAN.md` in the project's folder: the goal in one line, everything the owner asked for as a list, what was picked and why, and how both of you will know it is finished, in the owner's words.
A request leaves the list only when it is done or the owner drops it, because requests have been
lost along the way. On a big job, mark a step done only after its own check passed, so a fresh chat
can carry on from the file.

`PLAN.md` keeps a `## Proven` list, one line per check: check | result | commit or version | date.
Record with it the uncommitted edits, settings, dependencies and test data the run used, because the
same commit can test differently with those changed. A pass is reused only when the tested version
matches, including those, so compare before running it again, and re-run when the match cannot be
shown. A changed file, a risky or shared change, a release with differences or a new symptom means
it runs again. The reply says which passes were carried over, so a fresh chat does
not re-prove work that is already proven.

`DECISIONS.md` in the same folder, when there is one, holds choices already made. Do not ask them
again or undo them silently, because they are part of what the owner has already settled.

For a big job, give the plan to a fresh helper that has not seen the chat and ask which questions it
would still need answered. You wrote it knowing the whole chat, so you cannot see what it leaves out.

Keep the file about the current job so the owner can find its state without reconstructing the
conversation. When it ends, replace the body, keep the `## Proven` list and one dated line under `## Done`.

## Building

**The least code that does the job.** The owner maintains it alone and cannot tell needed code from
extra code. Prefer, in order: a pattern the project already uses, the platform's own feature,
something already installed, then the smallest clear new code. Add no feature, setting or wrapper
nobody asked for, and leave nearby code alone. Input checks, data safety, security and accessibility
stay intact, because those fail silently.
Where a deliberate shortcut is left in the code, mark it with a comment starting `shortcut:` saying what was skipped and why, so a later search lists them; other things put off go in `PLAN.md`.

For a ready-made app, check its own settings before opening code, because the requested capability may already be built in.

Before reusing an existing alert or notification path, confirm it still reaches the owner end to end, because a successful send alone does not prove delivery.

**"Be ambitious" or "go all out"** widens the thing that was named: its empty and error states,
the full flow, keyboard use and polish. Write what that adds into `PLAN.md`. A whole new area, such
as accounts or sharing, is offered in one line and built only if the owner picks it, because ambition
within the request does not authorise a different job.

**Tests prove the requested behaviour.** For each listed check a test can prove, use an existing
test or add one that fails before the implementation and passes after it. Take them one at a time, because writing them all up front tests imagined behaviour. Keep their expectations intact; loosening them hides a failure.

A failing test is written in `PLAN.md` as flaky and set aside, so it does not hold the release, only
when all of these hold: it passes alone and on one rerun, it does not cover the change, and the change
is not risky. Hours have gone on repeating tests where the fault was in the test, not the app.
Otherwise chase it before release.

**Separate parts run at the same time** when the tool can run helpers, so the owner is not left
waiting. [helpers.md](helpers.md) says how to hand work out without helpers overwriting each other.
The first piece is the smallest slice that opens, so the owner sees something early.

**Other chats may be working in the same project.** Check which branch is checked out in the same
command that changes it, and leave unfinished changes you did not make, so another chat's branch
switch or edits cannot be overwritten.

## Showing it

The steps above are how you work, not what you tell the owner; when one question blocks the work, give that question and what happens after it, because a process tour does not clear the block.

**Early, with the link.** As soon as it runs, use the project's way of putting it in front of the
owner and say what to try. Label it as a first look that is not checked yet while the other AI's
review runs, so the owner can steer without mistaking it for finished work. Changes that cannot
be undone by restoring the old version, and packages other people download, wait for their checks.
The work is called finished only after that review.

**Long work shows where it stands**: what is running, what is finished, and roughly how long is
left, without being asked, because silence leaves the owner unable to tell progress from a stall.

**Run the real thing** after the last change where the owner uses it, including computer and phone
sizes for a page, because tests alone cannot show the deployed result. The owner needs what you
observed in everyday words; commands and output stay out of the reply unless asked for.

**Checks end as passed, failed or couldn't tell**, because a guessed pass can label broken work done.

**After three failed tries at the same fault, stop retrying.** Work out what the tries showed, ask the
other AI for a fresh look, and carry on with the parts that do not depend on it, because repeating
the same approach without new evidence has stopped helping.

**Finishing includes merging, releasing, and closing the helpers and copies you opened**, so the
owner is not left with an unfinished handoff. A pull request's title says what changed for the owner;
its description gives the problem in their words, the fix and the proof, so it can be judged without the chat.

## Done

- Every request on the list in `PLAN.md` is met and was tried after the last change (a pass in
  `## Proven` on unchanged files counts), or is named as not tried, with when it will be.
- For a new look, the finished screen matches the picture the owner picked.
- The other AI saw the final change when its size called for it, or the reply says why not.
- No fault that loses data, opens a security hole or breaks what was asked for is still open. If one
  is, the job is reported as not finished.
- Nothing is left running or waiting without the reply saying so, and the reply ends with the one
  next step, if there is one.
