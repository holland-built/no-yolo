---
name: fix
description: "Use when the user says fix, broken, failing, erroring, crashed or slow, or pastes an error or a failing command, even when the fix looks like one line, because a guessed fix without a reproduction is what this stops. Reproduces, shows the cause, fixes, shows it working. A page that looks or behaves wrong without an error goes to improve."
---

# fix

Restore the behaviour the owner relies on by correcting a demonstrated cause. Guessed causes
have sent fixes after problems that were not there, so success needs a repeatable failure that
passes after the change and a run of the real thing the owner uses.

## The constraints

If the script or service is not where the owner said, find where it really runs by checking the host's cron, systemd or container first, because the reproduction must happen there.

**Get a repeatable reproduction before you change any code.** A command that goes red on
this bug and green when it is gone. Reading code to build that reproduction is fine; reading
code *instead* of building it is the mistake. Keep the command and its real failing output.

If you cannot build one, say so and say what you tried. A change made without a reproduction
is a guess; report it as unverified rather than fixed.

The steps above are how you work, not what you tell the owner; when reproduction is blocked, give the missing prerequisite and one line on what follows, because a plan of reviews and checks cannot clear the block.

**Show the cause, do not argue it.** Use experiments that tell competing explanations apart,
and report the expected and observed results. Those results must demonstrate why the reproduction
failed; confidence from reading the code is not evidence of a cause.
You have it when you can name in one sentence why the reproduction failed.

**When the investigation stops producing new evidence, get a second read** rather than trying
harder. Write the symptom, the reproduction, and what is ruled out and how to
`<work>/fix-second-read.md` with your file-writing tool first, not through the shell. `<build skill>` is
the `build` skill's folder, beside this one. `<work>` here and below is a new folder for
this run (the session's scratchpad when the system prompt names one), written out as a full path,
because two chats using the same fixed file name overwrite each other. Free text goes in a file,
never typed into the command, because a backtick or `$(...)` in an error message would run in the
shell.

```bash
python3 "<build skill>/scripts/other_ai.py" codex "<work>/fix-second-read.md"
```

End that file with "What would you check next?". The `build` skill's [other-ai.md](../build/other-ai.md)
explains the command. Use `claude` in place of `codex` when you are Codex. `NO SECOND OPINION` means it
failed, not that it agreed.

**Correct the cause, and stop there.** The change is limited to what fixing the demonstrated
cause requires — not the smallest possible patch, and not a tidy-up of the code around it. A
fix buried inside a cleanup cannot be reviewed.

Inside that limit, write the least code that corrects it. Prefer what the project already
uses, then the standard library, then a dependency already installed, because the owner maintains
the code alone. Keep input checks, data safety, security and accessibility intact; those fail
silently. Search what uses the changed code, even for a one-line fix, so callers keep the behaviour
they rely on. If much uses it, or the fault came back, it gets the review.
Leave nearby code, comments and formatting alone; mention unrelated dead code rather than
deleting it, so the owner can review the fix on its own.

## Only when changing page code

When the fix changes page code, look up the current browser feature first, because models lean
on old patterns and a native feature can be the smaller fix:

```bash
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 search "<2-5 word capability>"
DISABLE_TELEMETRY=1 npx -y modern-web-guidance@1.0.1 retrieve "<id>"
```

Keep `DISABLE_TELEMETRY=1` and leave app and customer names out of the search, because the tool
otherwise reports searches to Google. The reply does not mention this unless a guide changed what the owner will see.

## Prove the fix

**Keep the reproduction's standard intact.** Loosening a test or its
expected output hides the bug instead of fixing it. If the check itself was wrong, say so and
show why before touching it.

**Stop after three attempts at the same cause.** Say what each attempt showed and hand it to
the user, or get the second read above. More attempts past that rarely add evidence.

**A different AI reviews the final diff** (Codex when Claude made the fix, Claude when Codex did),
because the fix you just wrote is the one you are worst placed to judge. Size it by risk, not line
count: a one-line or wording fix does not need it unless it can lose data, touches permissions or
shared code, or fixes a fault that came back, because those are where a second look has caught real faults. Mark your new files by name so the diff
shows them, and check it is not empty. Write the symptom and the reproduction (the command and its
failing output) to `<work>/fix-review-brief.md`, and leave your diagnosis out, because a reviewer handed
the conclusion tends to agree with it. Over about 400 lines, split the diff by file and send one call per
part, because a reviewer cannot hold a big diff in one read and misses things. End the brief with:

> Find what is wrong with this change: does it make that failure go away without hiding it, and does it
> break anything a caller relies on? Flag code the fix does not need. Name any obvious case of this bug
> (another input that fails the same way, a caller that relies on the changed behaviour) that no test
> covers, looking at all the tests. Where the brief says nothing, judge by what a reasonable person using
> it would expect. Ignore style. Label each blocker, should or nit. None is a valid answer. End with a Set
> aside list: one line per behaviour you chose not to judge.

```bash
git add -N "<new file 1>" "<new file 2>"
git diff <base> -- "<changed file 1>" "<changed file 2>" > "<work>/fix-review.diff"
python3 "<build skill>/scripts/other_ai.py" codex "<work>/fix-review-brief.md" "<work>/fix-review.diff"
```

Read the Set aside list too, so nothing is dropped silently.

Check each finding against the code yourself, then resolve it by weighing the cost of leaving it: anything that loses data, exposes
a secret or leaves the bug in place gets fixed; decline the rest with a reason, because a fix that
grows during review stops being reviewable. An uncovered case is a blocker unless declined with a
reason, because the builder's blind spots can affect both code and tests. Keep the final review to the limit set
in [other-ai.md](../build/other-ai.md) to keep it from becoming an open-ended expansion; all tweaks
after the review go into that one re-check of the lines changed since, not a new check per tweak. A
blocker that cannot be waived still gets its own re-check there, and a blocker still open means not fixed.
If the other AI is missing or fails, say "Not checked by a second AI" and why, so a missing review
cannot be mistaken for approval.

**Show it working.** The reproduction going green, then the real thing running: the script, the
page, the command the owner actually uses. The owner needs the observed result in everyday words; output stays out of the reply unless asked for. If you could not run it,
or ran it and could not tell whether it worked, it is not fixed yet: say "unverified" or
"couldn't tell" and why. Do not call it fixed, even with a caveat, because that gives the owner a result they cannot rely on.

For a scheduled job, run it by hand once now after the change and name the next scheduled run by date, time and timezone as the remaining proof, because a manual pass does not prove the scheduler will run it.

**Put it live as soon as the reproduction goes green**, so the owner can try it while the review runs,
and call it "not checked yet" until the review is in. A change that putting the old version back would
not undo, such as one that moves data, waits for the review. So does a release of a public project, because
other people get it. Deleting data for good, and anything else
the global rules reserve, also waits for the owner's yes.

**One fault reported means looking for the same fault elsewhere.** Once the cause is known, search for
other places with that same cause; do not promise the sweep before reproduction, because its scope depends on the demonstrated cause. Fix those that share the code, and name the rest, because one
reported symptom can expose a fault that affects more than one caller.

## Done

- The reproduction went red before and green after, and you saw both
- You can name the cause in one sentence, and the expected and observed results show it
- The change covers the cause and nothing else
- The real thing ran, not only its test
- A different AI reviewed the diff with no blocker left open, or its risk did not need it, or you
  said why not

The passing reproduction and real run cover the final change, because an earlier pass proves a
different version. Tweaks after the review share the one re-check of the lines changed since.
Name any unmet check and why it could not be completed, so the owner can distinguish a proven fix
from unfinished or unverified work.
