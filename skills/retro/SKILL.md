---
name: retro
description: "Use when the user asks for a retro or retrospective, or is frustrated at repeating a correction: I told you that 10 times, how many times do I have to say it, still doing it, you keep doing this, why did this take so long, what went wrong. Finds why it happened and the setup change that stops it coming back."
---

<!-- Adapted from mattpocock/skills (MIT), skills/engineering/retro, v1.3.2, 2026-11-13. Changed: step 1 points at this setup's `writing` skill; step 2 names where Claude Code and Codex keep session logs; step 3 offers git hooks and local scripts, never CI jobs, because GitHub runs no checks here; step 4 follows the owner's rules on which changes go straight in; the description also fires on repeated corrections ("I told you that 10 times"), and the agent may start it unprompted, because the owner wants a repeat mistake audited rather than only apologised for. -->

The user has asked for a **retrospective**. You are suggesting improvements to the coding agent's **environment** to improve future runs.

## Steps

1. Load the `writing` skill for the writing style guide (Claude Code: the Skill tool; Codex: `$writing`, or read its `SKILL.md`).

2. Read the primary sources for the session the user specifies. This may mean searching through session logs on this machine: Claude Code keeps them as `.jsonl` files under `~/.claude/projects/<project-folder>/`, Codex under `~/.codex/sessions/<year>/<month>/<day>/`. Several chats run at once, so find the right one by session ID when known, else by project folder and time, not by which is newest. If the user doesn't specify a session, default to the current one. Say which evidence could not be found.

3. Look for candidates for improvement in these categories.

- **Navigation**: how easy was it for the agent to find the right files? Are there hidden dependencies between files? Would a **navigation pointer** make it easier? _Use when_ the session took a long time to find a piece of information.
- **Automated checks**: are there automated checks that could catch errors the agent made? Linting, typing, tests, filesystem linters? Read the repo's own check command first (its `package.json`/build-tool `lint`/`check` scripts, its git hooks), so a check that already exists but sits unwired or silently broken is the finding, not a reinvention. A repo with no **guardrail** (no pre-commit hook or local script running its lint/typecheck/test command) is itself a finding: an un-linted repo is a standing missed opportunity, not a neutral default. _Use when_ the agent made a mistake an automated check could have caught, or the repo has no guardrail at all.
- **Coding standards**: should the **reviewer agent** be given a new rule to enforce? Should an existing rule be removed or clarified? Classify the violation first: a **mechanical** one (a fixed syntactic pattern, a banned API, an import shape, a file-location rule) gets a deterministic check, full stop: a custom rule in the repo's own linter, or a new pre-commit hook, whichever the repo's language and existing guardrail make cheapest. Default to building the check over writing the rule. Reserve `CODING_STANDARDS.md` for genuine **judgement calls** (cross-file consistency, "matches the surrounding style," anything no guardrail could ever substitute for). _Use when_ the reviewer agent failed to catch a mistake.
- **Global AGENTS.md**: are there any steering instructions that should be moved to coding standards (or automated checks) instead? _Use when_ the AGENTS.md file is particularly large - in the repo OR the user's global scope.
- **Tool economy**: did the agent make expensive tool calls that could be streamlined? Is there any custom tooling (CLI's, MCP's) that is particularly token-inefficient? _Use when_ the agent made an expensive tool call.
- **No-ops**: look for instructions in steering files that don't modify the agent's behavior. _Use when_ the steering files are large and unwieldy.
- **Information access**: look for opportunities to increase the agent's access to information. Teeing dev server logs, readonly access to third-party services. _Use when_ a crucial piece of information was not available to the agent.

4. Present these candidates to the user, in order of severity. Small changes to a rule or a skill go in and are reported in one line; the kinds the global rules say to show first wait for the owner. Fix the immediate mistake first when the job in hand already allows changes; when the owner only asked for the retro, report it instead.

## Reference

### Implementation vs Review

Remember that all work goes through two stages: implementation and review. The implementation agent has the most **context pressure**. They are responsible for exploration, writing code, and debugging failures.

The review agent has the least context pressure - it receives a diff, so no exploration needed. It often does not need to write code or debug.

This means that the review agent should be responsible for imposing coding standards, not the implementation agent.

### Files

You have access to several files in the repo:

- `CLAUDE.md`/`AGENTS.md`: these files are pushed to the context window of any agent working in this repo. Keep what only the owner knows (audience, decisions, limits, the reasons behind rules) and **navigation pointers**; move the rest to skills, docs or checks.
- `CODING_STANDARDS.md`: this file is read during review, not implementation. Add **navigation pointers** to docs folders if the standards file gets more than 1,000 lines long.
- Docs: use docs as references files, pointed to by other files. Look for existing docs before writing new ones.
- Skills: use skills for docs (since their description goes into the agent's context window), or for user-invoked commands. Follow the advice in the `writing` skill.
