---
name: github-readme
description: "Use when the user says write a README, make the github docs simpler, clean up the repo, tidy the repo, get this ready for GitHub, make it public, or wants a docs pass or repo cleanup on anything in git. Short README with badges and a numbered quick start, the rest folded away, nothing personal, a working .gitignore."
---

# github-readme

Make a repo that a stranger can use in five minutes and that gives away nothing about where it
was built. Follow the shape below before inventing a new one, because every departure costs a
review round.

Many readers are not programmers. Everyday words, short sentences, one idea each. Say who does
what so a newcomer can follow the instructions without translating them. Judge the result from
the rendered README and the privacy checks below. Where it is safe to run here, the quick start
was tried with sample data; otherwise the report says it was not tried.

Find and read the repo before describing or planning changes to it. If it cannot be found, ask
for its folder and say its contents are unknown; a README or secret claim needs a read or scan,
because an assumed problem sends the cleanup after the wrong thing.

The checklist is how you work, not the owner's plan; when the folder is missing, give that one
blocker and what follows it, because the later checks cannot be scoped yet.

## README shape

The whole page is built so a reader opens only what they need.

- **Title** is the repo name. Right under it, a row of shields.io badges for the main tools,
  the platforms it runs on, and how to run the tests. The user calls this the flair; it gives
  visitors the project's identity and requirements at a glance.
- **Two or three plain sentences** next: what it does, how long it takes and what you end up with, so the reader
  can decide whether to start.
- **Tables** wherever things are compared or listed: commands (Command | What it does), what you
  need (Where | Needs), repo layout (Path | Holds), options (Flag | Meaning | Default),
  troubleshooting (Symptom | Cause | Fix). Three or four columns at most, so it reads on a phone, where a reader
  needs to find one row without scanning a paragraph.
- **A numbered quick start** of five steps or fewer, one action per step, so the reader can track progress to a
  working result. Put optional reference material after it so setup remains easy to follow.
- **Everything past the quick start** goes in `<details>` blocks with a bold `<summary>` title:
  `<summary><b>Teardown</b></summary>`. Readers can reach setup without searching through reference material.
- **Warnings stay visible.** Anything about deleting, overwriting or publishing data goes in a
  `> [!WARNING]` block that is never inside a folded section. A reader who never opens the
  details still has to see it.
- **Use cases, as a table.** Wherever the project has real examples, show them as a "Type this |
  What happens" table (or "You want to | Do this" for things that are not commands). A reader
  learns what a tool is for faster from three real uses than from a description of it. A table
  holds short examples a reader types into the tool, such as `/fix the login page`. A command
  they copy into a shell to install or run something goes in a code block with its comment above,
  and the table row points to it.
- **Screenshots where there is something to see.** A page, a dashboard, a report, or terminal
  output a reader will meet gets a screenshot from a real run, saved as PNG in `docs/images/` with alt
  text that says what it shows. A screenshot is published data, so open every one and check it
  before committing: no real names, hosts, addresses, paths, tokens or customer data. Crop or
  rerun with sample data rather than blurring. Then strip the hidden data a file can carry
  (device, date, location) with `exiftool -all= -overwrite_original docs/images/*`
  (`brew install exiftool`), because a picture that looks clean can still name the machine. A
  project with nothing visual gets none.
- **Markdown tables, not HTML layouts.** Cards and two-column `<table>` blocks are long to read
  in the source and break on a phone. Use a markdown table instead.
- **Say each thing once.** A command list, credit or explanation appears in one place, and
  anything else that needs it points there, so copies do not drift apart as the repo changes.

When tidying an existing README, measure it first: show the user a table of each section's
lines now, proposed lines, and what goes, and wait for a go before editing. Cutting a public page
is easier to judge as a plan than as a finished diff.

## Copy-paste commands

Every command a reader might copy gets a comment on its own line directly above it, saying in
plain words what it does. One comment per command, never at the end of the line, because the
reader copies the line and the comment travels with it as a reminder.

```bash
# make your own copy of the settings file, then open it to edit
cp config.env.example config.env && nano config.env
```

Commands, paths, flags and error text are copied exactly. A reader pastes them, so a typo
becomes their bug.

After writing, read every code block again and fix any command that has no comment directly above it; this check most often fails on the first pass.

Show a personal login with `sudo`, not root or a shared account, so access belongs to an
identifiable person. Say what access it needs (which commands, which folders) rather than
locking it down.

## Nothing personal, anywhere in the repo

The repo must carry no trace of where or by whom it was built. That means no local folder paths
(`/Users/...`, `/home/...`), usernames, real hostnames, domain names, IP addresses, MAC
addresses, customer or company names, emails, tokens or keys. It applies to the README, docs,
code comments, example output, tests and commit messages, because GitHub shows all of them.

Use obvious placeholders instead:

| Instead of | Write |
|---|---|
| A username or owner | `<you>` or `jsmith` |
| A server or other host | `server1` or `<host>` |
| An IP address | `10.0.0.x` |
| A MAC address | `aa:bb:cc:dd:ee:ff` |
| A domain | `example.com` |

Before every commit, search the tracked files, the staged diff and the commit message for
these and fix any hit. Show the user the search and its result, so they can see the check ran
rather than take it on trust. Sample output and example logs are where real addresses slip in
most often, so read those hits closely.

```bash
# search every tracked file plus what is staged for anything that identifies a person, host, network or secret
{ git ls-files -z | xargs -0 cat; git diff --cached; } | grep -niE '/Users/|/home/|C:\\Users|<your-username>|<your-surname>|[0-9]{1,3}(\.[0-9]{1,3}){3}|([0-9a-f]{2}:){5}[0-9a-f]{2}|[a-z0-9._-]+@[a-z0-9-]+\.[a-z]{2,}|\.(local|lan|corp|internal)([^a-z]|$)|token|api[_-]?key|secret|password|BEGIN (RSA |OPENSSH )?PRIVATE KEY'
```

Add to the pattern the real names of customers, companies, tenants, hosts and people that
came up in the project, because a generic search cannot know them. Placeholders such as
`10.0.0.x` and the word `token` in prose will match, so read the hits rather than count them.

The search covers what is being committed now. Older commits are not rewritten: if history
already holds something identifying, say so and let the user decide, because rewriting history
changes every clone and a leaked secret needs rotating either way.

## Secrets: run gitleaks as well

The grep above finds the words `token` and `password`, but a real key rarely carries either.
`gitleaks` matches the shapes themselves — `AKIA…`, `ghp_…`, `xoxb-…`, several hundred more —
and it reads every commit, which the grep cannot. The two find different things, so run both.

```bash
# every commit in this repo, not just what is about to be committed
gitleaks git --redact --no-banner .
# and the files on disk, including anything not yet staged
gitleaks dir --redact --no-banner .
```

A hit in the working tree is fixed before the repo goes public. A hit in history is the user's
call: say which commit and which file, and say plainly that the key must be replaced whether or
not the history is rewritten, because a published key is already gone. Do not make the repo
public until the owner confirms every leaked key has been replaced; only the owner changes its
visibility to public, because cleaning today's files does not make old credentials safe.

If `gitleaks` is not installed, say so and carry on with the grep. A scan that did
not run is "couldn't tell", never a clean result. It is `brew install gitleaks`.

This does not replace the identity search above: gitleaks looks for keys and knows nothing
about the user's name, home path, customers or hosts.

## .gitignore

Every repo has one. It covers real config files (a `.example` copy is committed instead),
secrets and tokens, local state, logs, OS junk such as `.DS_Store`, editor and agent folders
(`.claude/settings.local.json`, `.orca/`), and build or cache output, so local settings
and generated files do not become published content.

Check with `git status --ignored` that the real config and secrets are ignored, and that nothing
of that kind is already tracked. If something like that is tracked, tell the user before removing
it, because removing it now does not take it out of git history and they may want to rewrite or
rotate it.

## Clean root folder

The root holds only the README, the main entry command, a config example, LICENSE if there is
one, and dotfiles, so the first thing a visitor sees on GitHub is the command to run. Everything else goes in a folder: `scripts/` for scripts, `docs/` for notes,
`tests/` for tests, and a folder per tool such as `terraform/`.

When files move, update every path that points at them: scripts, tests, other READMEs, CI
files. Then run the test suite and show it passing. Stage every related change together, so git
never holds half a refactor.

## Retired things leave no trace

When a skill, command or tool is retired or parked, remove every reference to it in the same
change: installer steps, README tables, counts and badges, uninstall lists, and helper folders it
needed. Search the repo for its name and fix every hit. A half-removed tool still installs and
still shows up in the docs, so readers set up something that no longer exists.

## Naming

Do not name a repo after someone else's product, because visitors could mistake it for that
product. If a rename is needed, offer about ten options in a table with the idea behind each,
recommend one, and let the user choose. The name is theirs to make, and hard to change once it
is public.

## Look official: badges, topics, releases

A visitor decides in seconds whether a repo is maintained. Three things on the repo page answer
that, and each must show something true, because a badge that is wrong or stale does more harm
than no badge.

- **Badges** under the title: the latest release and the last commit, alongside the tools and
  platforms. They are shields.io links built from the repo's own `<owner>/<repo>`, which is
  already public in its URL: `https://img.shields.io/github/v/release/<owner>/<repo>` and
  `https://img.shields.io/github/last-commit/<owner>/<repo>`. Add a release badge only once a
  release exists.
- **Topics and description.** Five to ten lowercase topics that a stranger would search for, and a one-line
  description in plain words, so the repo is findable. Set them with `gh repo edit <owner>/<repo>
  --description "..." --add-topic a,b,c`, then check them with
  `gh repo view <owner>/<repo> --json description,repositoryTopics`.
- **A dated release** (`vYYYY-MM-DD`) when something a user installs or runs has changed since the
  last one: a command added, removed or renamed, different install steps, or changed behaviour
  the README describes. Judge that from the code and install files, not the README: a wording fix,
  or newly documenting something that already worked, gets no release, because release notes that
  read like new features when nothing shipped mislead the people who follow the repo. Write the
  notes from the full diff since the latest release's tag (`gh release view --json tagName`), in
  plain words under Added, Changed and Removed, then `gh release create <tag> --title <tag>
  --notes-file <file>`. A second release on the same day takes `vYYYY-MM-DD.2`. A repo with no
  releases starts one only when the user asks.

## Before finishing

Run the `humanizer` skill on all the prose, because a README that reads like a chatbot loses the
non-programmer reader in the first paragraph. Em dashes are the tell the user notices first, so
none survive. (Claude: Skill tool; Codex: open its `SKILL.md`).

Ask the other AI (Codex from Claude, Claude from Codex) to review the README and the diff before the
final push, using the `build` skill's [other-ai.md](../build/other-ai.md). A model is a poor judge of its own work, and a public repo is expensive
to fix after the fact. If the other AI is missing, skip it and say so once, because
reviewing your own work is the thing this step exists to avoid.

GitHub shows only what is pushed. When the user is reviewing on GitHub, or asked for the repo to
be published, commit, push, and give them the link to the repo or the README. Otherwise leave
the commit local and say so.

## Done

- The rendered README matches the approved shape: badges, an opening that explains the result,
  readable tables and real use cases, a numbered quick start, folded reference material and
  visible warnings. Screenshots were opened and checked, their metadata was stripped, and each
  copyable command has its comment. There are no HTML layouts, duplicate explanations or em dashes.
- Where it is safe to run here, the quick start was tried with sample data; otherwise the report
  says it was not tried. The root matches the layout above; searches find no retired references, and tests pass
  after any file moves.
- Identity searches cover tracked files, the staged diff and the commit message; their shown
  results contain no real identifying details. `git status --ignored` confirms config and secrets
  are ignored and untracked. Both `gitleaks` scans have shown results or an explicit missing-scan
  report; history hits are named with the need to replace the key.
- The repo page shows accurate badges, topics and a description. Any release follows the
  behaviour-change rule above. The prose went through `humanizer`; the other AI reviewed the
  README and diff, or its absence was reported.
- The requested delivery is verifiable: a pushed repo or README link for review or publication
  on GitHub, or a reported local commit otherwise. Any unavailable screenshot or other unmet
  check is named in the report.
