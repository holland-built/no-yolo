---
name: better
description: "Use when the owner types /better (or $better in Codex) followed by any ask (the login page is broken, make the whole site better, add a dark mode toggle, rewrite the interface), or says make my prompt better, write me a prompt, a prompt to paste into another chat, how should I ask this, or rewrite my prompt. Sharpens the ask, hands it to build, fix or improve when one fits, adds every other skill and saved lesson that fits, and runs it. When the owner wants a prompt for another chat, it writes the prompt and does not run it. Also use when the owner says grill me, interview me, ask me your questions first, or stress-test this plan: asks short rounds of questions and saves the decisions."
---

# better

Turn the owner's ask into a prompt that achieves their goal, preserves their decisions and
names how the result will be checked. Run it here unless the deliverable is a prompt for elsewhere.
The owner is not a programmer, and their asks often arrive as a fix they have already picked
("make the button blue"). Reframing that fix as a goal leaves room for a better result. Success is
the requested outcome with evidence, or a usable prompt when they asked for one to take elsewhere.

`/better` (Claude Code) or `$better` (Codex) is the one command the owner remembers. They have many
skills and have taught the AI lessons from videos and past sessions, but they will not remember which skill does what.
So the rewrite does the remembering: the owner says "/better make the whole site better" and the
rewrite names every skill and lesson that job should use.

## Where the ask goes

Decide this before rewriting, because it changes what the rewrite is for.

**Questions come first only when the owner asks to be questioned.** "Grill me", "interview me", "ask
me your questions first" or "stress-test this" means follow [questions.md](questions.md). Any other
ask runs without a round of questions, even a vague one, because the owner has said many times to
pick the best option and carry on.

**A prompt for somewhere else is written and not run.** When what the owner wants back is a prompt
(the ask starts with "prompt", says "write me a prompt", "a prompt to paste" or "make this prompt
better", or names another chat, session, project or tool as the place it will run), the prompt is
the whole job. Running it here would change files in the wrong project. When it is unclear whether
they want it run, write it and do not run it, because an unwanted run changes files and an unrun
prompt costs the owner one word to start. "Prompt" as a part of a screen ("the prompt box is
broken") is an ordinary ask.

**Making, mending or improving something here goes to one workflow skill.** `build`, `fix` and
`improve` carry checks a rewrite cannot: a failing check before a fix, a different AI on the plan
and the change, tests at phone and desktop size. Naming one in the rewrite does not load it, so load
it before any other work and pass the rewrite as its ask. Loading means the Skill tool in Claude
Code, and opening and following its `SKILL.md` in Codex.

| The ask is about | Load |
|---|---|
| an error message, a crash or a failing command, on a page or anywhere else; something slow or broken that is not a page | `fix` |
| an existing page or screen that looks, feels or behaves wrong with no error shown, even when the owner says "broken" | `improve` |
| only choices or pictures of how something could look ("show me three layouts") | `site-design` |
| something that does not exist yet | `build` |

"The login page is broken" with no error named goes to `improve`, which applies the `fix` rule to
broken behavior itself. This table repeats the three skills' descriptions; when they differ, the
descriptions in the live skill list win, because those are the ones kept up to date. An ask that
holds two of these is split, each under its own skill, and run in order only when one needs the other's result.

**Everything else is rewritten and run.** A deck, a document, research or a question has its own
skill or none, and the sections below pick it. A question ("can we do this?") is rewritten as a
question and answered; it is not permission to build or change anything.

**A change to the owner's own setup is shown first.** Rules, skills, folders, hooks and what gets
deleted belong to the owner, so the rewrite asks for the plan or the exact new wording, shows it, and
stops there until the owner agrees. Memory notes are the exception: those are just saved.

## What the rewrite carries

Add only the lines the ask needs. A full set of fields can bury a small request.

Every ask draws on the relevant skills and saved lessons. Carry the other constraints only where
they change the work, because a check that adds nothing makes the prompt longer without making it better.

When the ask is handed to `build`, `fix`, `improve` or `site-design`, leave out the plan page, the score and round
limit, and questions to the owner, because that skill has its own review rounds and its own way of
asking, and two sets of rounds spend the usage limit twice. The rewrite then carries what the skill
cannot work out alone: the goal, the owner's idea as one option, the other skills and saved lessons
that fit, and the finish line. The same goes for any skill with its own rules, such as the deck skill: name the
skill and leave its rules to it, because restating them made a trial deck prompt half again as long and
read as over-prescribed to a blind judge.

**Use every skill and lesson that fits.** Read the skill list this session shows (names
and descriptions), and pick every skill whose description fits the job, not only the first one.
Then read the project's own page, its `DECISIONS.md`, the saved memory notes, and the Obsidian notes in
`Memory/Lessons` whose names start with "better -", and pull in the corrections that apply as must-haves,
because a fresh run otherwise repeats old mistakes.
Name each skill in the rewrite with the part of the job it does, such as "`site-design` makes the
pictures to pick from, `better-interface` reviews the built screen". Pick from the live list, never from
memory, because a list from memory once left the main design skill out of a full app redesign.
[ask-to-skill.md](ask-to-skill.md) maps common asks to the skills that fit, as a starting point only. A
skill that does not change the work stays out, because each one costs time.

**Goal before fix.** Lead with the outcome the owner wants. A guess at a fix stays as one option
rather than the instruction. A requirement stays a requirement: an exact value ("use our brand blue"),
"it must", "only", "don't", or something the owner already picked goes in as written. For the guesses,
keep their idea as an option. The AI can then offer something better while the owner's idea stays
on the table. Example: "Change the button to blue" becomes "More people should notice the
sign-up button. One idea is making it blue; suggest others and recommend one."

**Plan on a page when there are several decisions.** When the ask leaves several
real choices open (layout, audience, scope, tools), the rewrite asks for the options as pictures on
one page, the recommended one first with the reason beside it, before building. Reacting to a
picture is easier than describing a preference. The owner picks the look; every other choice goes
ahead with the recommended option unless the owner says otherwise. One small choice that is not about
looks stays in chat as a stated pick, because a page costs more than it saves there.

**Say what to lean toward.** When the ask has a trade-off that the owner's global rules do not
already settle, name the tie-breaker the owner would pick, such as "simplest thing that works over
the most scalable" or "clear over clever" for writing. Skip it when the rules already cover it,
because repeating a rule adds nothing.

**Check access first.** For work here, first look in `~/AI` and Obsidian `Home/Apps and servers` for a missing location, because the notes may settle it without the owner. If access still needs something only the owner can supply, ask for that and pause dependent work. For a prompt to run elsewhere, name the prerequisite in the rewrite so it is checked before work starts there.

**Make quality observable.** When quality matters more than speed (a report, an audit, an analysis), the rewrite names what a top professional would do that the ask leaves out: the rawest source material, the methods and tools, and the evidence beyond the AI's own say-so. This leaves room to do work
the owner's proposed fix missed while giving them a way to judge it beyond the AI's own claim.
A source comparison, a reproduced finding or a test can establish quality; an expert persona cannot.
Skip it for quick fixes, where it only adds length.

**Aim past the task when the ask is a step toward something.** When the owner asks for an artifact that
exists to drive a decision (a QBR or customer deck, a status report, a leadership summary), the rewrite
names the outcome beyond it and asks for that too: "what changed, why, and what should we decide",
with the two or three most urgent decisions and the case for and against each. A refreshed template is
the smaller job; the decision is what the meeting is for. Skip it for creative or one-off work, where
there is no next step to aim at.

**Test it from the other side.** When the work will face someone who can say no (a customer deck,
a business case, a plan, a pitch), the rewrite asks for a check from that side: do what a skeptical buyer,
a competitor or the person signing off would do to find the weak point, then fix what it finds. Ask
for what they would do, not for writing in their voice, because a voice adds role play and finds nothing.
Skip it for internal tools and quick jobs, where nobody pushes back.

**Aim visual asks.** When the ask is about how a page or screen looks, name the skill that fits:
`site-design` for a new or unsettled look, `improve` for an existing page that feels wrong,
`better-interface` for a ranked review of a whole screen, and `better-ui` when only surfaces and icons
need polish. Name the part of the screen and the states to check (hover, selected, loading, empty,
phone width). If the owner gave a screenshot or link, say what to take from it (density, spacing,
type) and what to leave (its layout, its brand). Settle the layout before adding decorative
animation, because motion hides a weak layout. If the owner cannot say what feels off, have the AI
name the parts of that section in plain words so the owner can point at one. Do not
ask the owner for a reference, because that hands them a chore.

**Set a score and a round limit.** When the result is judged on quality (a page, design, report,
deck or piece of writing), add both to the rewrite yourself, because the owner has said they cannot
tell how long a job should run. In each round, a different AI (Codex when Claude did the work, Claude
when Codex did) scores the work out of 10 and names the weakest part, then the one that did the work
fixes that part. The other one scores because whoever built the work is a poor judge of it. The work
stops at 8 or when the rounds run out, and the owner gets the final score, so a page that fell short
never reads as finished. Allow 1 round for a small fix, up to 3 for a normal page or document, and up
to 5 only when the owner says "go all out", because rounds spend their usage limit. Skip this for asks
with a plain right answer, such as a bug fix or a lookup, where a test already says whether it worked.
The `build` skill's [other-ai.md](../build/other-ai.md) has the command. If the other AI is missing or
fails, say once that the work was not scored, and carry on. When the job compares pictures to pick
from, scoring starts on the one the owner picked, because a score on the options would steer the pick.
Use the goal's checks alongside the score, because a rating does not prove that a page works or a
claim is supported. Report any failed or unrun check with the final score.

**Tighten the contract.** When it mixes unrelated jobs, split them
so each gets its own finish line, and run the ones that do not depend on each other at the same time. When the form of the answer
matters, state it, such as "cause, evidence, smallest safe fix". For a diagnosis, review or
research, require evidence for each claim, with guesses labeled and unknowns named. Replace "think
harder" or "be very smart" with a check the result must pass, because a check changes the work.

**Let the AI design the setup.** When the ask is about speeding up or repeating work, use this
prompt, adapted to the ask:

> My goal is to speed up how fast you get work done. Can you analyze my chat history and existing
> skills to identify places where we can use helpers or repeatable workflows? Once you identify
> them, make a page showing the before and after changes and how it will work.

The page is where that stops until the owner agrees, because changes to their own setup are theirs to
decide.

Every rewrite ends with how both sides will know the work is finished, in terms that can be
checked: a page that loads, a test that passes, a file that exists. Without it, the AI decides
for itself when to stop.

## Learning from corrections

When the owner corrects a /better result (a wrong skill, a missed lesson, a prompt that went too far or
not far enough), save it the same day as one short note in Obsidian `Memory/Lessons`, named
"better - <what to do>", saying when it applies and why. The next run reads those notes, so the owner
says each correction once. The notes live in Obsidian rather than in this folder because this skill is
published, and a correction can name a customer or a private detail.

## Missing information

When the answer to something would change the rewrite, pick the likely answer and state it as an
assumption in the rewrite, where the owner can correct it. Ask only for what only the owner can
supply, such as a password, a sign-in, the pick of a look, or a yes the global rules reserve for them.

Assumptions may fill in an approach, not invent project facts: include services, cards or values only when the owner or checked sources establish them, because a guessed detail under Must-haves becomes work nobody asked for.

If the ask is already clear, say so in one line and run it as written. A rewrite for its own sake
wastes the owner's time.

## What the owner sees

When access blocks work here, give the missing prerequisite and a short prompt, without a separate plan; the workflow and review rounds are how you work, not changes to the owner's ask.

Otherwise lead with the better prompt in a code block, so it can be copied. Under it, one line naming the skills it uses, so the owner learns them without memorising them, then one line per change to the owner's ask saying what changed and why, for a reader who skims.

When it runs here, carry straight on without asking: load the workflow skill if one was picked, and
each other named skill as the work reaches it.

When it is a prompt for somewhere else, stop after the prompt and its explanation. The other chat
has seen none of this conversation, so the prompt says what it needs in full: the goal, the folder
and files by full path, what is already decided, what to leave alone, and the finish line. Write a
saved lesson out in its own words rather than by name, and name a skill only when the other chat is
Claude Code or Codex on this machine, because nothing else has them. Read the other project first when
it is on this disk, so the prompt names real files, and change nothing there. The last line says where
to paste it, and that replying `run` runs it here instead.

## Done

Compare the rewrite with the original ask and the saved decisions: the goal, requirements and
boundaries are intact, the relevant installed skills and lessons are included, and the finish line
names observable evidence. For work run here, the chosen workflow's Done is met, or the reply names what remains unverified. For a prompt to take elsewhere, the complete prompt is
on screen, its local paths have been checked, and it has not been run. When the owner asked to be
questioned, done is what `questions.md` says instead.
