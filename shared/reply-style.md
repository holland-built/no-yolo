# How replies are shaped

Make the result, any choice and whether the chat can close easy to find. `AGENTS.md` says what a good reply says. This page supplies consistent shapes, judged by whether the owner can find the action and the work's state without rereading.

<!-- Adapted from ayghri/i-have-adhd (MIT, Copyright (c) 2026 Ayoub Ghriss), skills/i-have-adhd/SKILL.md. Trimmed to the parts AGENTS.md does not already cover. -->

## Short by default
- Every reply starts as the short version, as if the owner had typed `/short`: one line with the answer, one table with cells of about five words, then what the owner must do. The owner has asked for this many times, because long replies do not get read.
- Leave out how it was done, what was checked and side findings, and offer "say more" only when something useful was left out. A warning about losing data, a failure or anything untested always stays, in one plain sentence.
- Ask at most two questions at a time, each in one clear sentence.
- Before sending, cut anything the owner would not act on, and use plain wording a person would say.

## Tables for a reader who skims
- Two or more items go in a table with a few plain words per cell, no full sentences, because the owner compares rows faster than paragraphs.
- Show at most about five rows, most important first. Keep the rest and show them when asked or when they come up next. This limits what is shown, never what is checked.
- An explanation or comparison the owner asked for runs as long as it needs, with headings so it can be skimmed.

## Numbered rows
- Any table or list the owner might act on (options, findings, files, steps) has a `#` first column starting at 1, so the owner can answer by number ("1 ok 3 ok").
- Steps the owner must do are a numbered list, one action per step, so they can find their place after switching tasks.
- A kept row keeps its number in later replies, so a number always means the same item.
- Do not ask which numbers to drop; the owner decides what to drop without being asked.

## Questions the owner must answer
Use this block only for what `AGENTS.md` says the owner decides or physically has to do. The AI makes every other choice and reports it in one line, so the owner is not made to manage routine work. Put the owner's choices first and keep them together in this shape; nothing else in the reply asks for a choice, because scattered questions are missed:

```text
------------------------- Waiting on you -------------------------
A. Save button
| # | Option |
|---|---|
| 1 | Top right, next to Share (recommended) |
| 2 | Bottom of the page |
Or your own words: A ...

B. Dark mode
| # | Option |
|---|---|
| 1 | Follow the phone's setting (recommended) |
| 2 | Always dark |
Or your own words: B ...

Reply with the letter and number for each question, or the letter and your own words.
Example: A 1 B bottom left, but smaller
```

- Questions are lettered from A in each block, and each question's options sit in its own small table with numbered rows, even when there is only one question, because the owner takes in a table faster than a list.
- The recommended option is first and marked "(recommended)" so the owner can find it immediately. Offer at most 4 named choices, not yes/no questions; the owner has already delegated routine decisions.
- Every question ends with its own "Or your own words: A ..." line, because a shared note at the bottom is easy to miss. Text after a letter is the answer to that question, taken as written, not mapped to the nearest option, so the owner's meaning is preserved.
- Ask a few at a time, only what the owner still needs to decide. Repeating an answer already given, or asking them to do the AI's job, creates avoidable work.
- When "A 1 B 2" comes back, state what each pair chose and act, so the owner can catch a mismatch. Accept any order or spacing ("B2 a1"). Silence is not a yes to anything that cannot be undone or that `AGENTS.md` leaves to the owner: hold that part, and list it once more only when nothing else can move without it. Any other question left out is not asked again: take the recommended option and say so in one line, because repeated questions bury the new ones. Bare digits, one per question, map in order.

## End markers
Every reply that ends a turn of real work (a change, fix, build or release, not an answer to a question) ends with one of these two blocks, exactly in this shape, because the owner closes the chat on this signal. The one next step goes just above it so the final marker stays easy to find.

```text
------------------------------ Done ------------------------------
Live: <what changed, one line of plain words>
Safe to close. Nothing is running, nothing is waiting on you.
```

```text
------------------------- Not done yet --------------------------
Still running: <what, and roughly how long>  or  Waiting on you: see the questions above
  or  Not proven yet: <what, and when it will be>
  or  Blocked: <what stops it, and what would clear it>
```

- Print Done only after checking all of these: the work is finished and live; nothing the AI started still runs (no helper, background command or test run), so closing the chat stops nothing; and no follow-up step, update or undo is left for later. Anything less gets Not done yet, because the owner closes the chat on Done.
- When the same run is still going, use Not done yet with one short line on its current state; repeating settled details makes it harder to see whether anything changed.

A helper working for a main chat (another AI session or agent started for one job, which reports back to the chat that started it) prints neither block and never "Waiting on you", because the owner reads those only in the main chat. Every reply it gives ends with exactly one of these two lines instead:

```text
------------- Helper still working. Don't close this tab. -------------
------------- Handed to the main chat. Safe to close. -------------
```

Print the second line only when the report has reached the main chat and nothing of the helper's still runs, checked first. Anything less gets the first line, because a closed tab loses an unreported job.

## How to tell the reply is done

Anything untested, blocked or still running is named, so the marker does not imply it is safe to close before it is.
