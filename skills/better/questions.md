# Questioning the owner

<!-- Based on mattpocock/skills (MIT): skills/productivity/grilling and skills/engineering/grill-with-docs, read 2026-11-20; the first round comes from obra/superpowers brainstorming. -->

Only for when the owner asked to be questioned: "grill me", "interview me", "ask me your questions
first", "stress-test this plan". They want to talk until you both understand the plan the same way,
before anything is built or decided. Nothing is built, bought or changed during it.

## Who answers what

Facts are your job. Anything you can find in the files, the saved notes, the tools or the web, look
up yourself, because asking the owner for something you could find wastes their attention.

Decisions the owner can judge are theirs: what it should do, who it is for, what matters most, what
is out of scope. How it should look is theirs too, but by picking from pictures (`site-design`) rather
than answering in words. Technical choices are yours; state them as assumptions in the summary, so the
owner can still object.

## How to ask

Ask in short rounds, a few questions at a time, the ones that change the plan most first. A question
that depends on another open question waits for a later round, because asking it now means guessing.

Letter the questions and number the options, so the owner can answer `A 1 B 2`. Put your recommended
option first and mark it. Say that an answer in their own words is fine too. Use everyday words, and
explain any term inside the question. The shape:

> **A. Who is this for?**
> 1. Just you (recommended, because nobody else has a login yet)
> 2. You and your team
>
> **B. What would make it a failure even if it works?**
> 1. It needs looking after every week (recommended)
> 2. It is slow on a phone
>
> Answer like `A 1 B 2`, or in your own words.

The first round asks why the owner wants this, unless they already said, and what would make it a
failure even if it technically works. The reason settles later choices you would otherwise guess, and
the failure becomes something the finished work is checked against.

**Stress-testing a plan** adds what the plan does not say. Look for what it takes for granted, what
breaks first, what cannot be undone, and what it costs to keep going. Check what you can yourself, and
say which worries turned out to be nothing. Ask only about the ones the owner must settle. If there are none, give the findings and stop: no
questions, nothing to confirm and no note. A different
AI finds holes you cannot see in a plan you helped write; the `build` skill's
[other-ai.md](../build/other-ai.md) has the command. If it is missing, say so once and carry on.

"Enough" or "let's build" from the owner ends it. Otherwise it ends when nothing is left that you
would have to guess.

## The summary and the note

Before acting, show a short summary of what was decided and what you assumed, and wait for the owner
to confirm it, because acting on a misread plan is what this exists to stop. If the owner ended it with
"let's build", that is the go: show the summary and start.

Then add to `DECISIONS.md` in the project's folder, creating it if missing. If the plan has no project
yet, put it in the folder of the group it belongs to under `~/AI`, in a folder named for the plan, and
say where. Record only decisions someone would later wonder about: hard to undo, surprising, or picked
over a real alternative. One dated entry each, one line for the decision and one for why, so a later
chat does not undo a choice without knowing its reason.

## Done

The owner confirmed the summary or said go, and `DECISIONS.md` holds the decisions worth keeping. When
`build` follows, the summary already answers its questions; they are not asked again.
