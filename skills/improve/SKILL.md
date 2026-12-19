---
name: improve
description: "Use when the owner says improve, make it better, clean it up, polish, or complains about how an existing page, app, dashboard or screen looks or behaves: looks terrible, looks like a mess, cramped, really busy, hard to read, text too small, infinite scrolling, can't scroll it on my phone, a button that does nothing, doesn't look like the mockup. Checks it at phone and desktop size, shows pictures to pick from when the look changes, fixes it and tries it live. Crashes, error messages, failing commands and things that are not screens go to fix; new pages or features go to build; a whole new look goes to site-design."
---

# improve

Make an existing web page or app better to use, on a phone and on a computer. The owner is not a
programmer and judges by looking and by using the thing, so this skill chooses the checks and the
owner only picks between pictures. Success is the affected tasks working on the live page after
the last change, with any changed look matching the picture the owner picked.

## What the owner is really asking

A complaint can concern behaviour (scrolling, taps that do nothing, zoom, wrong
times) even when the words sound visual; that is a reason to try the page, not a diagnosis. The words describe what is wrong, not how to fix it, and
literal fixes have made screens worse. So use the page first, find the cause, and say so when a
different fix would serve better.

If the named app or folder is missing, search `~/AI` and Obsidian `Home/Apps and servers`, then check the closest matches against the described screen before ruling them out; a different name does not make a candidate wrong.

A named kind of problem keeps the work to that kind: "the wording is bad" is a wording job. A feeling ("it's
cramped", "make it better") starts with a walk through the page, and what that finds decides the
checks. If nothing found matches the feeling, name the visible parts of that section in plain words so the owner
can point at the problem.

"What is this?", "can we?" and "don't code" get an answer and change nothing, because a question
or discussion is not permission to change the app.

## One fault reported means looking for the rest

The owner's most repeated complaint about this kind of work is "you're again just fixing what I
told you". When one fault is found, check the rest of the page for the same fault, then every
other screen that uses the same part, and fix them together.

Keep the sweep to that fault. List different faults noticed on the way in the reply as one short list, unfixed, because
unasked changes cost the owner time to find and undo.

## The checklists

Load the skill for the area the walk-through points at, so its checks address the observed
problem. Use the harness's skill tool, or read its `SKILL.md` when no such tool is available:

| Area | Skill |
|---|---|
| Keyboard, screen readers, contrast, zoom | `better-accessibility` |
| Grouping, alignment, resizing, reading order | `better-layout` |
| Labels, errors, empty screens | `better-writing` |
| Text size, wrapping, cut-off text | `better-typography` |
| Colours and contrast | `better-colors` |
| Corners, shadows, icons | `better-ui` |
| Movement and transitions | `better-motion` |
| A whole screen, all of the above in one ranked list | `better-interface` |
| A new layout | `site-design` |

Whatever the checklist, clean and readable wins here: normal-size text, little scrolling, parts
that match each other, and nothing extra.

Before writing custom code for something browsers may now do themselves, look up the
current way with the search command under "Web pages" in the [build skill](../build/SKILL.md), because
models lean on old patterns. Keep its `DISABLE_TELEMETRY=1` setting, and leave app and customer names out
of the search, because the tool otherwise reports searches to Google.

## Pictures first when the look changes

The owner decides by looking, so a change to how something looks starts with pictures, before any
code.

- Show several real options side by side on one page, beside the current version, at a size where
  the text can be read. Stack them when they do not fit; nothing scrolls sideways. A small change
  needs only a picture of that part.
- The recommended option comes first, with the reason in one line. Letter each decision and number
  its options (A 1, A 2, B 1), a few at a time, with room for a free answer.
- Have the other AI look at the pictures once before the owner does. It may drop or improve an
  option. When `site-design` made the pictures, its look is this one, so they are not reviewed twice. The pick is the owner's, so no AI picks the look and the look is not built until the
  owner has answered.
- The project's approved design, brand or parts list wins over a new idea. When none exists, the
  look is open, and the owner's rules page says where ideas come from.

No pictures are needed for a fix that only changes behaviour, or one that only restores the look
already approved: clipped text, a broken layout, a missing button, a screen that drifted from the
picture that was picked. These can proceed while the owner chooses, because they do not depend
on a new visual decision.

The picked picture is the specification. Before calling it done, take a picture of the finished
screen at the same size and compare them. A difference in layout, order, size, spacing, colour or
controls is a fault to fix, because the picked picture is what the owner agreed to; real data in
place of sample text is expected.

## The task list is the test

Each app has an `IMPROVE_TASKS.md` beside its code: five to ten things a person does and what they
should see, such as "Drag the timeline: the time and the video follow the finger". Use the one
that exists. If there is none, write it from how the app works now, because an old request may
describe something since dropped. When the owner only asked a question or for a review, keep the list in
your notes and add no file, because a review does not authorise project changes. In a public
project it holds no customer names or private details, because publishing them exposes them for good.

Run the tasks before forming an opinion and again after changes, since a picture cannot show that
scrolling or a tap works.

- Use a phone-size browser with touch switched on, on WebKit (the iPhone's engine) when it is
  available, and a desktop browser at 1440 x 900. A narrow desktop window shows layout only, so it
  cannot pass a touch task.
- Run the browsers where the project's own page says to. Tests on the owner's Mac slow everything
  else down, so prefer a home test server when the project names one.
- Pinch-zoom needs a real two-finger gesture. Without one, that task is "couldn't tell", because
  a visual approximation does not test the gesture.
- Record each task as passed, failed or couldn't tell, and on which device or imitation of one. A
  last check on the owner's real phone covers what imitation cannot, such as video playback.

**Match the test to the change.** Small changes have waited hours on full runs.

| Change | Test |
|---|---|
| One part of one screen | The tasks that touch it, plus a look at that page at both sizes |
| A part several screens share, or the page frame | The tasks on every screen that uses it |
| A release for other people | The project's whole set, once, unless the reuse rule below covers it |

A full run on a matching version stands for an identical release. A changed release re-checks
everything its differences could affect, a risky or shared change gets the full run, and a new
symptom means re-check, because a pass proves only the version it ran on.

Between attempts, rerun only what failed and what the fix touched.

For behaviour that is broken, have a check that fails now and passes afterwards, because a fix
without one is a guess.

## A second AI checks the work

The AI that made the change does not approve it. Before the owner is told it is finished, a
different one reviews the change and the before and after pictures: Codex when Claude did the work,
Claude when Codex did. This catches blind spots shared by the implementation and its tests.
A one-line fix does not need this, unless the change can lose data, touches permissions or shared
code, or fixes a fault that came back. Those always get this check and a full re-run, whatever the
size, because they are where small changes have done the most harm.

Give the reviewer the owner's own words, the picked picture, the task results, the changed code and
the checklist lines that apply, since it starts knowing none of them. Ask for problems a person
would hit, most serious first.

The `build` skill's [other-ai.md](../build/other-ai.md) has the one command for both directions. Add each
picture with `--image`. This one final check also covers a screen `site-design` built, so that page
does not order a second one.

Keep review to the limit set in [other-ai.md](../build/other-ai.md), so it does not expand the job indefinitely. For remaining disagreements
about something other than the look, choose what best fits the owner's words and give the pick and reason in one line. A fault in this change that loses data or weakens security is fixed because the owner
cannot safely use the result with it left open. One that was there before goes in the reply, worst first, instead of
being fixed unasked. When the other AI cannot be reached, say the check did not
happen; silence is not approval.

## Getting it in front of the owner

The steps above are how you work, not what you tell the owner; when access blocks work, give the missing prerequisite and what the owner will see next, because test files, browser settings and review rounds do not help clear the block.

Follow the project's own page for how changes are saved, reviewed and put live. Know the way back before a live change so it can be
undone if it fails. Leave other chats' unfinished changes alone so their work is not lost.

Once the check above passes, put the change where the owner uses the app and give the link, so
they can try it while any wider tests finish. Separate screens can arrive as they are ready, so
independent work does not keep the owner waiting. A package for other people waits until everything
is finished and tested.

After each change, confirm the page is showing the new version before retesting, because a saved
old copy makes the test prove nothing. If the live page cannot be reached, call the change
untested.

After three failed attempts at the same fault, stop retrying. Work out what each showed, ask the other AI
for a fresh look, and carry on with the parts that do not depend on it, because repeating an approach
without new evidence has stopped helping.

During long work, the owner needs what is finished, what is running and roughly how long is left,
because silence looks like a stall.

## Done

- Every task for the area passes at both sizes on the live page after the last change, nothing
  that worked before is broken, and anything that could not be told is named. Passes on parts the
  last change could not affect stand, as the project's `## Proven` list records, and the reply says
  which were carried over.
- The same fault was looked for on the rest of the page and wherever the same part is used.
- If the look changed, the owner picked it and the finished screen matches the pick.
- A different AI checked it, or the reply says that did not happen.
- The reply is short: what is different now, the link, before and after pictures, anything
  left over and the next step if there is one, in everyday words a non-programmer can act on.
