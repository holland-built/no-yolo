# Asking the other AI

The other AI is the one that did not build: Codex when you are Claude, Claude when you are Codex.
Other skills, such as `better`, use this page too.

## The command

Write the question to a file first, in a new folder for this run, because two chats using the same
file name overwrite each other, and quotes inside a typed command can run by accident. Then, from
the project's folder:

```bash
python3 "<this skill>/scripts/other_ai.py" codex "<work>/brief.md" "<work>/change.diff"
```

Use `claude` in place of `codex` when you are Codex. `<this skill>` is the folder this page is in. The
script needs Python 3 and the other AI's command-line tool, signed in to the owner's subscription.
It lets the other AI read and not edit, stops after 15 minutes (`--minutes`), and limits how many
calls run at once. Allow the command itself more time than that, or run it in the background.

An answer counts only when the script ends without an error. `NO SECOND OPINION` means nothing was
checked: try once more if the reason could pass, then carry on and tell the owner once. Inside a
sandbox with no network the call fails; ask for network access the normal way, not around it.

The default effort is medium. Use `--effort low` only for the narrow step check and the re-check, and `--effort high`
only for a hard fault that a sharper question did not solve. A sharper question helps more than
effort, and the owner's weekly limit is shared by everything.

## What to ask

**Before a big or risky build**, put the plan in the brief with these two questions:

> What would make this the wrong approach? Concrete failure cases, not style.
> List the checks this must pass before it counts as done: behaviours and edge cases, one plain line
> each, no test code. Mark the ones a runnable check can prove.

Skip the first question when the owner's picked picture already settles the approach. Put the checks
in `PLAN.md`. They come from the side that does not build, so the builder's blind spots do not shape
the test of its own work.

**After a major or risky step**, at low effort, with the plan and that step's change:

> Is anything off-plan or broken? Answer yes or no, then one line.

Keep it that narrow. A broad question at low effort returns a confident pass that means little. Check
a yes against the code before acting on it.

**After the last change** (the final review), with the intent, what is out of scope, and the checks
from `PLAN.md`. Helper changes the other AI already checked go in as context; the diff is what is new
or changed in combination, so the same code is not reviewed twice:

> Review this change. Report only faults that would crash it or make it do the wrong thing in the
> intended case, code the intent does not need, and new code where a simpler piece the project
> already has would do. Name each check or obvious case no test covers,
> looking at all the tests, not only those in the change. Where the plan says nothing, judge by what a
> reasonable person would expect. Ignore style. Label each blocker, should or nit. None is a valid
> answer. End with a Set aside list: one line per behaviour you chose not to judge.

New files do not show up in a diff until they are marked, so mark your own by name first:

```bash
git add -N "<new file 1>" "<new file 2>"
git diff <base> -- "<changed file 1>" "<changed file 2>" > "<work>/change.diff"
```

Over about 400 lines, split the diff by file or step, one call each, because a reviewer misses
things in a long read. Files outside git go in whole instead of as a diff.

**For looks**, add the picked picture and the screenshot of the finished screen with `--image`, once each,
and ask for every difference in layout, order, size, spacing, colour and controls. The script
also asks it to say what each picture shows first, so an answer from an AI that could not open them is
easy to spot.

## What to do with the findings

Check each one against the code first. Judge it by what it costs if left, not by its label:

- It loses data, exposes a secret, or breaks what was asked for: fix it. These cannot be waived.
- A guard for a case that does not matter, or a small slowdown: decline it in one line. Review loops
  grow a change one cheap fix at a time, and the owner maintains every line.
- No test covers it: add the test, or decline it in one line with a reason.
- It comes from an unclear brief: fix the brief and ask again.
- The Set aside list: read it, and judge anything the owner would care about.

Prefer the fix that removes code. If you declined every real finding two rounds in a row, say so,
because that is rubber-stamping.

**One check, one round of fixes, one re-check.** This is the one review limit, and it covers the
final review cycle only; other pages point here instead of setting their own, so no job gets stacked
rounds. The picture review, the plan check and the risky-step check stay at their own stages and do
not use it up. The re-check gets only the lines
changed since the first check plus the findings, at `--effort low`, because it confirms the fixes
rather than starting a new review. A third round rarely finds what the second missed.
Settle small disagreements yourself and say what you overrode. A fault that cannot be waived gets
re-checked on its own, and if it is still open the job is reported as failed, not done.
