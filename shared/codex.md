# Calling Codex

Which AI and model does which job is in `AGENTS.md` beside this page ("Handing work to other agents"),
and the review limit is in the `build` skill's `other-ai.md`. This page covers only the command, the
background jobs and spare credit, so each rule has one home.

## The command

```bash
python3 -I ~/.claude/shared/codex-exec.py --skip-git-repo-check --sandbox read-only \
  -c model=<model> -c model_reasoning_effort=<effort> "<the prompt>"
```

It lets at most 8 Codex calls run at once on this computer, because more at once drew "429 Too Many
Requests" and every call hung. A call stops after 15 minutes (`CODEX_TIME_LIMIT_MINUTES`). To build
rather than review, use `--sandbox workspace-write -C <copy>`. Empty output, `CODEX TIMED OUT` or
`CODEX QUEUE FULL` means it failed: report that, not a pass.

## Background jobs (`--full` on macOS)

- `codex-watchdog.py` says when a Codex job passes 40 minutes or a helper passes the `Time limit:
  N minutes` line in its brief, and stops a read-only call at 30 minutes. Log: `~/.claude/state/codex-watchdog.log`.
- `codex-review-cleanup.py` archives old one-off reviews every Sunday. Log: `~/.claude/state/codex-review-cleanup.log`.
- If you once patched the Codex plugin to review only replies that changed files (`lastTurnChangedFiles` in
  `stop-review-gate-hook.mjs`), the watchdog warns when an update drops the patch. Copy the function back from the
  older plugin version on disk. Without that patch there is nothing to do.

## Spare credit

When `usage-pick.py` prints `SPARE:`, a plan has credit that is lost at its reset soon. Give that side the
open work the owner already asked for. Do not start new features, redesigns or anything the owner did not ask for.
