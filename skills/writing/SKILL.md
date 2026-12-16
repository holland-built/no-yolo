---
name: writing
description: "Use when creating or changing a file an AI reads as instructions (a SKILL.md, CLAUDE.md, AGENTS.md, an output style or a memory file), or when the user says the instructions are not working."
---

# writing

Create instructions that help the AI achieve the owner's goal while preserving the context and
boundaries only the owner can supply. Finished instructions give the AI room to choose its approach
and provide a test, command, screenshot or other observable way to judge the result.

Over-prescribed prompts constrain the work to the author's plan. Lead with the goal, why it
matters, the necessary constraints and a definition of done, so the AI can pursue the outcome.
Anthropic's own guidance says prompts written for prior models are often too prescriptive and reduce output quality.

## The constraints

**Instructions are guidance, not enforcement.** When breaking a rule would cause the project's stated harm, put a permission ask rule or hook first in the proposal, because wording alone cannot stop the action; adding it stays within the owner's authorised scope.

**Leave judgment work open.** A step list narrows the model to the author's version
of the job, and the model's own plan is usually better. Keep numbered steps only where order is
genuinely load-bearing — a destructive command, an auth flow, a sequence where doing two before
one breaks something.

**Normal volume.** No `CRITICAL`, no shouted `MUST` or `NEVER`. Say the constraint plainly and say why it exists, because emphasis over-applies and an anxious file produces an anxious, hedging model.

**Describe success, not a list of failures.** A run of prohibitions anchors toward the very
failure it names. Keep a prohibition while the failure it prevents still happens here, and
put the reason beside it: what goes wrong, and for whom. A rule written as a story of one bad
session gets applied to that session's problem only.

**Give the reason with every rule.** The reason guides unstated decisions and keeps a rule from
being applied in the wrong place. When a rule has no reason, add one only if the file or context
establishes it; otherwise preserve the rule and report the gap, because inventing a reason can
change what the owner meant.

**Say when to stop.** These models expand scope on their own, and the fix is an explicit
definition of done, not more instructions. Every instruction file ends with what finished
looks like, in terms that can be checked.

**Ask for evidence, not private reasoning.** A request to expose internal reasoning can be refused outright, a real API error, not a style issue, and does not verify the result. Ask for the test output, sources or other observable
evidence the owner needs to assess the work.

**Write for the reader.** Describe who reads the output and what they need to do with it.
An owner-maintained file uses words the owner uses, because they must be able to edit it alone even when an AI is its main reader.
Word and sentence caps can starve hard answers, and narration bans can hide progress mid-task.
Prompts to think carefully, be thorough or show the work add no missing context; replace them
with the evidence that establishes success. Leave model names and dates out of rules, because
both go stale. Use harness-specific tools only when needed, with the other harness's equivalent
or a plain-words fallback, so the instructions work in either environment.

**Frontmatter is routing, and routing is allowed to be keen.** The `description` decides
whether the skill is reached for at all, and skills under-trigger more often than they
over-trigger. Name the situations plainly, including the words the user actually uses.
Keep the frontmatter to the open standard's fields (`name`, `description`, `license`,
`compatibility`, `metadata`, `allowed-tools`), because other tools reject the rest. The name is
lowercase letters, digits and single hyphens, at most 64 characters, and matches the folder; the
description is at most 1,024 characters and says what the skill does and when, in third person.
Codex CLI shows the model only skill names by default, so the name itself should say the job.

**When the output shape keeps coming out slightly wrong, show it.** Add one to five real examples
of finished output from runs the user accepted, instead of another rule, because a shape is easier
to copy than to describe. Make them differ, because a model copies a single example closely. Take
out names and private details first, because skills here are published.

**Test a skill against no skill.** For a new skill, run two or three prompts the user would
really type, once with the skill and once without, and compare the results. A skill whose output is
no better than the bare model's is only costing context. A change to an existing skill is sized to
the change, because a full trial on a small edit spends runs and finds nothing: wording that changes
no behaviour needs no trial, and a behaviour change gets one before-and-after prompt on the changed
part, against the old copy. When a description changes, and only then, also check the near-misses,
prompts that share words with the skill but belong to a neighbour, with `skill-audit`'s
`trigger_test.py`, because a keener description can quietly take requests from the skill next to it.
For a `CLAUDE.md` or memory file, one fresh-session trial of the changed instruction is enough; use a harmless scenario that exercises the rule, because a full skill comparison tests routing those files do not have.

**Lay a skill out so it gets read.** Keep a `SKILL.md` under 500 lines and link every other file
straight from it, one level deep. A harness that previews a long or nested file can miss rules
at the bottom of a chain; a reference file over 100 lines starts with
a contents list for the same reason. Where a step must run the same way every time (money,
deletion, a migration), make it a script, because a script runs identically on every model, and
put its install line beside it so the skill works on a fresh machine.

**Match how the owner is spoken to.** Everything the owner reads follows "What a good reply looks
like" in the global rules page (`~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md` leads to it): the answer first, everyday words, no recap. An instruction file that
ignores it teaches the model to ignore it.

## Before changing an existing file

Ask what each line is doing before cutting it, and sort it into one of two piles. **Context
stays** — the audience, the environment, the quality bar, tool mechanics, and the reason
behind any rule, because only the user knows those. **Behaviour goes** when the model would do
it unprompted anyway. Length is not the test, and when a line could plausibly sit in either
pile, it stays.

A prohibition stays when the failure it prevents still happens here. Delete it only when you
can say what changed.

When a cut is contested, `/claude-api prompt-audit` in Claude Code is the careful version of this
(from Codex, read Anthropic's live prompting guidance and the file side by side instead) — it reads
the file against Anthropic's own dated-pattern list and hands back a report and a proposed diff
without applying anything.

## Done

The steps above are how you work, not what you tell the owner; report the changed instruction, its evidence and any blocker, because a tour of tests and helpers does not explain the result.

Compare the edited file with the original: the audience, environment, safety boundaries, owner's
decisions and tool mechanics remain intact. Rules have supported reasons or are reported as gaps;
the opening names the goal and the final section names observable completion checks. For skills,
validate the frontmatter and reference paths against the setup's skill standard (`STANDARD.md` beside the skill folders), if present. Record what the
before-and-after prompt trials and relevant routing checks showed, or name any checks not run and
why. A cleaner-looking file alone does not establish better behaviour.
