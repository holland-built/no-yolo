# Handing parts to helpers

For a build with two or more parts that do not depend on each other. A job of a few minutes is
quicker done yourself, because a helper has to read everything again first. If your tool cannot run
helpers, take the parts in turn. Independent parts run at the same time, up to about 4 at once,
because more than that has left helpers queuing for the same test server.

## Before starting

- **Each helper that edits works in its own copy of the project on its own branch**
  (`git worktree add`, or the tool's own option for it), so helpers do not overwrite each other.
  When an Orca worker needs its own copy, let `worker-start` make it (`--worktree new-child`), because
  a copy made by hand is one Orca cannot track or clean up. A worker that only reads can share yours.
- **A copy starts from the last commit.** Commit your own finished changes first, or the helper will
  not have them. Private settings files are missing from a copy too; name the ones its tests need.
- **Parts that change the same or neighbouring lines go to one helper**, in order.
- **Nobody gets a whole screen at once.** The first job is the smallest slice that opens, so the owner
  sees something early. Then hand out the next slices.

## What each brief says

- The job, the files and the part of each one it may change.
- A time limit. At the limit the helper stops and reports what is done and what is left.
- Its own place to test (a port, a folder, a test database), because separate copies still share a
  server.
- The picked picture and the part of it to match, when the job changes a look.
- The checks that prove it done, and the test files to run. Helpers do not run the full test set.
  The helper saves the raw test output in a file, with the commit it ran on and any uncommitted
  edits, settings, dependencies and test data it used.
- What it must not do: merge, push, release, install, message anyone, delete data, start more
  helpers, change the owner's AI setup, restart a home server, change Home Assistant, or touch
  passwords and logins. Workers run with safety prompts skipped, so this line is the only thing
  that stops them before those actions. Without that line a helper reads the global rules and may
  ship its own work.
- When it needs something or a permission is refused: stop and report, with the question.
- For an Orca worker: a one-line note on its card each time its state changes, with
  `orca worktree set --worktree active --comment "<what is happening>" --workspace-status in-progress`
  (or `in-review`, `completed`), so the owner sees progress without opening each worker.
- "Done means", ending with "stop and report what you could not find".

## When one reports

Read its change and its saved test output, since a report alone is a claim. Re-run its tests before
merging when the output is missing, when the tested version differs from what will be merged
(including uncommitted edits, settings, dependencies and test data), or when the match cannot be
shown, because the same tests on the same version show nothing new. The other AI checks each
helper's change as it lands, not all of them at the end, so fixes go back while the helper still
knows the job. Those checks count toward the final review in [other-ai.md](other-ai.md), which then
looks only at what is new or changed in combination, so no change is reviewed twice. Act on each report as it arrives.
After merging, run the tests once on the combined result, because two good changes can still break
each other.

When a helper runs out of time, keep what passes and make the rest a smaller job. Sending the same
brief again with a new limit has failed before.

Only you merge, release and talk to the owner. Once a helper's work is merged and tested, stop it
and remove its copy and branch with git's own commands (`git worktree remove`, `git branch -d`), run
from the main folder. An Orca worker is stopped and released through Orca instead, because Orca made
its copy and keeps track of it. These refuse when work might be lost. After a pull request merged as one
commit, git refuses to remove the branch even though the work landed: compare the branch with the main
version, and remove it only when nothing is missing. For any other refusal, find out why instead of forcing it.

## Done

Every helper is merged or reported as not merged, none is still running, and no copy is left open
without the owner being told.
