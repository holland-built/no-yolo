---
name: improve
description: "Use when the user says improve, make it better, polish, clean it up, this feels off, it's clunky, the colors/layout/buttons/wording/fonts/spacing are bad, animations feel janky or slow, or complains about how an existing web page, app, dashboard or screen looks or behaves. Tests at phone and desktop size, fixes, ships and retests. A page that behaves wrong, like a button that does nothing, comes here even if the user says broken; /fix is for crashes, errors and things that are not pages. New things go to /build, prompts to /better."
---

# improve

The user is not a programmer, reads replies in short bursts, and finds out what they want by using the thing. They
will never remember which design checklist does what, so this skill picks them. It covers web
pages and web apps, on a phone and on a desktop browser, because the user uses both.

## What the user actually asks for

Most of the user's requests are about behavior (scrolling, taps that do nothing, zoom, wrong
times), not colors and fonts. The complaint that came up again and again was
"you fixed one tiny thing and didn't look at everything" and "did you even test it". So test
behavior on a real screen size first, judge looks second, and sweep the whole app for the same
problem once one is found.

## Scope comes from the user's words, findings decide the checks

A named area keeps the work narrow: "make the colors better" uses `better-colors` and nothing
else. "Make it better", or a feeling ("it's clunky", "zoom sucks"), starts with a walkthrough,
and what the walkthrough finds decides which checklists run. Words alone are not enough, because
"the timeline feels off" sounds visual and is usually a behavior bug. When something feels off and
the walkthrough finds nothing that matches, describe in plain words the three to five parts that
section is made of, so the user can point at one.

The checklists are skills; load the ones that apply:

| Area | Skill |
|---|---|
| Keyboard, screen readers, contrast, zoom | `better-accessibility` |
| Grouping, alignment, resizing, reading order | `better-layout` |
| Labels, errors, empty states | `better-writing` |
| Type scale, wrapping, truncation | `better-typography` |
| Palettes, tokens, contrast | `better-colors` |
| Corners, shadows, icons | `better-ui` |
| Animation, transitions, enters and exits | `better-motion` |
| Not looking generic or templated | `frontend-design` |
| Design critique, audit and final polish against the project's DESIGN.md | `impeccable` (`critique`, `audit`, `polish`) |
| All seven `better-*` areas in one ranked report | `better-interface` |
| A new layout with several real options | `site-design` (variants on the real page, the referee model picks) |

Behavior has no checklist skill; the task list below is its checklist.

Before changing page code, look up the current browser feature for it, because models lean on old
patterns and a native feature often replaces a custom script:

```bash
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 search "<2-5 word capability>"
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 retrieve "<id>"
```

Keep `DISABLE_TELEMETRY=1` and leave app and customer names out of the search, because the tool
otherwise reports searches to Google. The reply does not mention this unless a guide changed what
the user will see.

## How deep to go

- **Quick**: one named thing. Codex and Fable each get one look at the proposed change,
  at the same time; if they agree, make it, and if not, use the normal rounds. Rerun the tasks the
  change touches, then the full list once at the end.
- **Normal** (the default, including plain "make it better"): walkthrough, the checklists the
  findings call for, agreement on each change as below.
- **Deep**: only when the user says "every screen", "everything" or similar. Every screen,
  `better-interface` plus `frontend-design` and `impeccable critique`, all reviewers per screen. Screenshot every screen in
  every state (phone upright, phone sideways, computer; live, recording, zoomed and so on), give
  Claude and Codex the same screenshots, and merge their findings into one list per screen. A
  screenshot the user took on their own phone beats a headless one. The user asked for this
  several times before it was written down. A deep run is a big job, so after each screen ask one
  checker, taking turns: Fable or Astra at low effort, called as `~/.claude/shared/codex.md`
  says. Ask only "Is anything off-plan or broken? Yes or no, then one
  line", and check a yes against the page before acting on it. This low effort is for these checks
  only; Fable's part in agreeing on changes stays at medium.

When the job changes how a page looks, the mockup comes first and everything after is checked
against it (`AGENTS.md` §7, "Mockup first"): a quick mockup of the change, picked by the referee model and shown to the user, or
the user's existing mockup, before the task list, testers or reviews below.

## The task list is the test

Each app gets a file of real user tasks, `IMPROVE_TASKS.md`, next to the app's code. Run any test
scripts the project already has as part of it. If the file is missing, write one: five to ten
things a person does and what they should see, such as "Drag the timeline: the time and video
follow the finger while dragging". Base each task on how the app works now and what its README
says, because an old request may describe something the user later changed or dropped.

Run every task at phone size and desktop size (1440 x 900) on the live page, and screenshot each
result. For phone size use Playwright with an iPhone device profile (`isMobile`, `hasTouch`), on WebKit,
the iPhone's engine, when it is installed, and run it through `~/.claude/shared/pw-remote.sh` so
the browsers load the Proxmox test server instead of the Mac (`AGENTS.md` §4), so
taps and drags are real touch events; a resized desktop window only checks layout, so a
touch task tested that way is marked couldn't tell. Say which device or emulation each result
came from. Touch emulation does not pinch by itself: a zoom task needs a real two-finger gesture (for
example two touch points sent through the Chrome DevTools protocol), or it is couldn't tell.

The task list runs before any opinion and again after every change, because screenshots alone
cannot show that scrolling, zoom or a tap works, and a change is not done because the code looks
right. Record each task as passed, failed or couldn't tell; never call a couldn't-tell a pass.
Tasks that already fail outside the area asked about are reported, not fixed, so a colors job
does not turn into a video job.

For broken behavior, use the `fix` skill's rule: a check that fails now and passes after, before
any code changes.

## Two reviewers, then agreement, then code

Claude and Codex review separately, so neither anchors the other. Codex in review mode will not
run commands or open files, and it does not have the checklist skills, so paste the code it needs
and the relevant rule lines from the loaded checklists into the prompt, and attach screenshots by
absolute path. The prompt goes after `--`, or the last image flag reads it as a file:

Use the reviewer command in `~/.claude/shared/codex.md`, adding the screenshots:

```bash
python3 -I ~/.claude/shared/codex-exec.py --skip-git-repo-check --sandbox read-only \
  -c model=gpt-6.1-sol -c model_reasoning_effort=medium \
  --image /abs/path/shot-phone.png --image /abs/path/shot-desktop.png -- \
  "<goal in the user's words>. <task results>. <code excerpt>. Review against these rules: <pasted rule lines>. List problems a user would hit, most serious first." < /dev/null
```

The user's rule: no code until Codex and Fable (at medium effort) agree on each change. This
skill's review rule wins over the general one in `CLAUDE.md` §6. Send all items in one prompt per round and argue only the
ones they disagree on, and build the agreed ones while the rest are argued, because they were never in doubt; at most two rounds on any item. If they still disagree, pick
against criteria in the user's own words where possible ("easy for anyone at home", "highest quality video",
"fewer buttons", "works one-handed on an iPhone"): tell the user the pick and the reason in one line
and carry on unless they object. You are not one of the two sides, so the pick is yours to make. When
neither option clearly wins, take the one you would recommend and say so in that same line. A retry of an agreed fix
needs no new agreement unless the approach changes.

**Fix screen by screen as findings arrive** (`CLAUDE.md` §5). Start a helper on a screen as soon
as its first agreed fix exists; later fixes reach it with SendMessage. Screens that
do not overlap run as separate helpers under `~/.claude/shared/helpers.md`, each with its own
test target, and each screen ships as its own pull request when its helper reports, so the user
can try it while other screens are still being audited. In a deep run, fixing screen 1 starts
while screen 2 is still being screenshotted.

**Picture checks before AI eyes** (cheapest check first, `AGENTS.md` §4). When the project has
Playwright `toHaveScreenshot` checks or a changed-tests-only script, run those first. Claude,
Codex and Fable then review the screens whose picture changed, the screens the user named, the
diff, and any screen the change reaches that has no picture check.

If you are Codex, you cannot start Fable or ask yourself for a second opinion, so stop
at the agreement step and hand the findings and proposed change to the user for Claude's read.

## Ship live, then test back and forth

The user's standing approval: each agreed fix goes live as soon as it is made, without asking
first. Live means wherever the
project's own deploy steps put it (its README says how); find it in the repo (deploy workflow, hosting
config, README). If none exists, there is no live yet: fix and test locally and say in one line
that the project has no deploy step. Before the first edit, write undo steps the way the project already does (for example a dated
entry in an `UNDO.md` file), because live changes need a way back.

After each fix, hard-reload the page or bump the file's version tag and confirm the new code
loaded, because cached files make a retest pass or fail on the old code. Then rerun the tasks at
both sizes, send Codex the diff and the new screenshots, and loop until the tasks pass and Codex
has no blocker. If the live page cannot be reached, the change is reported as untested, never as
done. Stop after three attempts on the same item and report what each attempt showed.

When one problem is found, search the app for the same cause and fix it there too, with the same
checks. Keep it to that cause; a sweep is not a general cleanup.

## When to ask

Never wait on the user. Only deleting data, spending money, a full Home Assistant restart or a
permission prompt stops for them (`AGENTS.md` §0), stated in one line as what is needed. Everything else carries on, with the reason said in one line. If the user says "don't ask again", save that as a memory note for the project and stop
asking there.

## Done

Every task that passed before still passes, every task for the area asked about passes at phone
and desktop size on the live page, and any other failures are listed as left over. The user has
seen before and after screenshots, Codex reviewed the final diff, every change was agreed by Codex
and Fable or picked with the reason given, and the undo steps are written. Report it as one short
table of what changed, the task results, and anything left over.
