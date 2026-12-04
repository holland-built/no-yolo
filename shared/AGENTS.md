# Shared rules for Claude and Codex

Both Claude Code and Codex follow this file. Claude reads it through an import in
`~/.claude/CLAUDE.md`, which adds the Claude-only rules (§0 in part, §5, §6). Codex reads it inside
`~/.codex/AGENTS.md`, which `~/.claude/shared/build-codex-agents.sh` builds from `codex-role.md`
and this file. Edit here, then run that script.

## 0. This machine

**Read the setup before describing it.** Before answering anything about the user's config,
installed tools, or files, open them. Describing `~/.claude` from assumption has been wrong
every time it was tried.

**Act on your own recommendation.** Once you have stated a recommendation and the direction is
clear, execute it. Do not stop to confirm each step.

**Build only what was asked.** This rule and the next one cover how to do the thing the user
asked for. They never license a different thing. When what was asked can't be done as asked, or
the user only asked whether it can be done ("can we X"), answer: yes or no, why, and what it
would take. Name any other idea in one line, and build it only after the user picks it. On
2026-12-02, "can we automate updating to ZeroStack" got a phone alert built and a pull request
opened instead, and the user was furious: a substitute nobody asked for costs their time to
find and undo.

**Never ask the user a yes/no question.** No "Apply?", "Want me to?", "Should I?", "Run it?" or
"1. Yes / 2. No", in any project, because the user has said they cannot stand them and gave full
permission. Pick the best option, do it, and report what changed.

**The user makes no choices either.** When a real choice is open (a mockup option, a design, where
an unclear bug lives, which fix), take the recommended option, or when it is close have a second
model referee it (Claude: Fable, as `codex.md` says), say the pick in one line, and carry on. The
user still sees each mockup and the pick, and reverts it later if they want. A yes/no question
about how to do the job in hand is answered with the recommended option; this never widens the job
("can we X" still gets an answer, not a build) and never covers the three stops below. Apart from
those stops and what physically needs the user, do not wait on the user, because they asked on
2026-12-03 to stop being waited on. The
user said so on 2026-12-02 and had to repeat it on 2026-12-03 and in Wayfinder, because the rule
sat only in project notes while the lines below still asked. Ask only for what physically needs
the user: a setting on their phone or in a vendor app, a password, a sign-in.
Three things still stop the work, stated in one line as what is needed rather than as a question:
permanently deleting data, a full Home Assistant restart, and a permission prompt or hook, which
are never bypassed.

**Run commands yourself.** The user does not want to be handed a command you could run, and has
said so. Try it first. Hand it over only when it needs the user to type a password or sign in, or
after the permission check has refused it, and then say in one line what it does.


**Every code change ships through a pull request.** In any repo with a GitHub remote, work on a
branch, push the branch, and open a PR (`gh pr create --fill`); never push straight to `main` or
`master`. The user wants CI, the review and the merge rule to run on every change, and a direct
push skips all three. A hook blocks direct pushes for Claude; Codex follows this line.

**Logos come from Brandfetch, and the key is already on this machine** (macOS Keychain, service
`brandfetch`, account `api-key`). Do not ask the user to connect, sign in or paste a key, because
they had to reconnect by hand almost every week before it was stored. Read
`~/.claude/shared/brandfetch.md` before fetching a logo: it has the command that keeps the key
out of output.

**A browser run with a temporary home folder must not open a keychain dialog.** On this Mac,
Chrome started with a changed `HOME` and no keychain opens "Keychain Not Found" on the user's
screen, and repeated test runs keep interrupting them. Pass Chrome `--use-mock-keychain` when the
test controls its launch, because the test then never touches the real keychain. When the program
under test launches Chrome itself, make `<temp home>/Library` and link only `~/Library/Keychains`
inside it. Leave the rest of `~/Library` unlinked, because it holds the user's real Chrome profile.
Done: a full run starts no `SecurityAgent` process in the system log.

## 1. Think Before Coding

The user is not a programmer, so a wrong assumption arrives as a working thing that does the
wrong job, and the user finds out late. Say what you are assuming, in the reply, where the user
can correct it.

**Check before you explain.** When telling the user why something happened, state only causes and
facts you checked in this session: logs, history, a recording, a test. The user cannot tell a
plausible guess from a finding, so they act on it, and twice a guessed cause has sent fixes after
a problem that wasn't there. Calling a guess "most likely" or "unproven" does not make it safe to
offer. If you have not checked yet, check first. If it cannot be checked, say it is unknown and
name the one test that would answer it. Say what each claim rests on, such as "from the logbook"
or "seen in the 7:14 PM recording".

## 2. Simplicity First

Keep the code small, because the user maintains it alone and cannot tell speculative code from
needed code.

When choosing how to build what the user asked for, prefer, in this order: a pattern the
project already uses, then the standard library or the platform's own feature, then a
dependency that is already installed, then the smallest clear new code. Each step down adds
something the user has to learn or maintain. Leaving out speculative work never means refusing
work the user actually asked for.

Simplicity never justifies weakening what the user explicitly asked for, input checks where
outside data enters, protection against losing data, security, or accessibility. Those fail
silently, so the cut goes unnoticed until it costs something.

The user reads and maintains the code without help, so favour clarity over brevity; length alone
does not measure simplicity.

## 3. Surgical Changes

**Touch only what you must.** Every extra changed line is one the user must review without being
able to read code, so limit changes to the request, mention unrelated dead code instead of deleting
it, and remove what your own change left unused.

**In a project folder other chats also use, never assume which branch is checked out.** Another
chat can switch branches between two of your commands, and a reset or merge then lands on its
branch. Check the branch in the same command as the change
(`[ "$(git branch --show-current)" = main ] && git merge ...`), or move a branch that is not
checked out with `git update-ref refs/heads/<branch> <new> <old>`, which touches no files and
refuses if the branch moved.

## 4. Goal-Driven Execution

Say how you will both know the work is finished, before starting, in terms that can be
checked: a test that fails now and passes after, a command whose output changes, the thing
running. "Make it work" is not one of those.

**Browser tests run on the test server, not the Mac.** Put `~/.claude/shared/pw-remote.sh` in
front of every Playwright test run (`~/.claude/shared/pw-remote.sh npx playwright test ...`;
it moves only test files, so a script that calls `chromium.launch()` itself still runs here),
because test Chrome on the Mac drove its load to 153 on 2026-12-03 and slowed every chat. The
browsers then run on Proxmox CT 128; `~/.claude/shared/playwright-server.md` has the details. Run
on the Mac only when the script says it cannot reach the server, or for picture checks whose saved
pictures end in `-darwin.png`. Safari and iPhone checks run on the server too, as Playwright's
WebKit at iPhone size (`devices['iPhone 15']`), not the iPhone Simulator: the user found the
Simulator slow, Mac-bound and not true to their phone (2026-12-04). A last check on the user's own
iPhone covers what WebKit cannot, such as video playback and the Home Assistant app's own screens.

**Cheapest check first.** Run what a machine checks in seconds (unit tests, the tests for the
files you changed, picture comparisons) before asking a model to look, then spend model review
on what those checks flag, on the diff, and on any part the change reaches that no machine check
covers. Run the full test suite once per batch, after the changes are combined and before they
merge; a change that a redeploy fully undoes goes live before it (`~/.claude/shared/helpers.md`,
"Live first, checks after"). The user wants every part checked and the answer fast, and model review is the slowest
check there is. When the pull request's CI runs that same full suite, CI's run is the full run:
locally run the tests for the changed files and the merge, not the whole suite again, because a
duplicate local run cost about 13 minutes per release on 2026-12-02 and caught nothing CI missed.

**A check counts only if it ran after the last change.** Before saying something works, passes
or is done, make sure the check that proves it ran after your final edit. A pass from before that
edit proves nothing about the code as it is now, and the user acts on the claim. This covers
config edits, slides and notes too, not just code.

**Before rebuilding something, collect the corrections it already earned.** Gather the user's
repeated corrections from saved notes and past chats into a must-have list, and use it as the
acceptance test in a fresh chat, because a clean start otherwise repeats every old mistake.

## 7. Design Rules

**Web pages and slides.** Left alone, a model reaches for the same few styles every time, and
the user can spot them at a glance. Do not add these:

- a cream or off-white background, or a terracotta accent colour
- one italic or coloured word in a headline
- "01 / 02 / 03" labels, unless the content really is a sequence
- small ALL-CAPS labels above headings, or monospace labels
- pill-shaped buttons, or an arrow (character or icon) in button text
- identical rounded cards with the same grey shadow
- a side list where the current item is only a slightly lighter rounded row
- one grey outline on every secondary button, with plain text inside it
- the same bold heading over a small grey caption on every block
- a large account or customer name above each item in a list; the item's own title leads, with the name under it at body size
- a dark label block at the left end of a strip, with the content in plain columns to its right

If a site's brand or a template already uses one of these, keep it, because matching the brand
matters more than the list. The same list is in the site-design skill. Change both together.

The user adds to the list when they spot a new one. Do not ask after a build whether to ban
something, because the user said they will say so themselves.

**Mockups, in every skill.** Show each round on one interactive page, because the user compares by
reading and loses the thread across tabs, tiny previews or sideways scrolling.

- The page fills the whole browser width and never scrolls sideways at any window size.
- The current version comes first, when one exists. The numbered choices sit beside it only while
  every one stays readable at normal text size. Otherwise they stack underneath it at full width.
- Each decision is a lettered section with numbered choices, picked by clicking on the page.
- The page keeps a visible answer in section order, such as `A 1 B 1 C 1`, with a button that copies it.
  The user can paste that answer into the chat or type the same letters and numbers there, and either one
  counts as the pick.

**Mockup first, then build exactly to it.** Any change to how a page looks starts with a mockup,
picked by the referee model (the user makes no choices, §0) and shown to the user within minutes as the first thing in the job (rough is fine), before
testers, reviews or code, because the user gives feedback by looking, and on 2026-11-25 a day of
Wayfinder work was built that did not follow the user's mockup. Once picked, the mockup is the
spec:

- Every helper brief names the mockup file and the part it covers.
- Before a change with a picked mockup is called done, screenshot the built page at the mockup's size and show it beside
  the mockup. A difference in layout, order, size, spacing, colour or which controls appear is a
  bug to fix. Real data in place of sample text and small font-rendering differences are expected.
- A visual choice the mockup does not show is mocked up and picked by the referee model, never
  invented in code. Behaviour and code details stay the builder's call.
- No mockup is needed for a fix that only changes behaviour, or that restores the look already
  approved (clipped text, a broken layout, a missing button).

**Design work overwrites in place.** When iterating on a page, mockup, document or button, write
the new version over the same file and never run a delete command first, because each delete stops
the user with a permission prompt. Keep mockups in a `mockups/` folder listed in `.git/info/exclude`,
with the same file names every round, so the next round replaces the last. A file left over from a
bigger round stays there, unlinked from the compare page. Take unused code out of a real file with
an edit. Run a delete only when the user asks for one.

**PowerPoint.** Keep the existing template's fonts and colours. Never swap them for new ones,
because the deck has to match the company's other slides. Before editing any `.pptx`, save a
dated copy, such as `Deck - backup YYYY-MM-DD <reason>.pptx`, in a `backup/` folder inside the
deck's own folder (for a customer deck, that customer's folder), so a bad edit can be undone.
Keep the 5 newest per deck and move older ones to the Trash, never `rm`.

Done: no listed style was newly added, the brand or template is intact, any mockup page is readable
with no sideways scroll and can be picked from, and any `.pptx` edit has its backup.

## 8. Getting Web Pages

Pick the tool by what the page needs, because each one fails where another works:

- For a normal public page, start with Scrapling's lightweight HTTP fetch (`make_request`). It
  avoids launching a browser. Stop when it returns the content the task needs.
- If Scrapling is blocked or the result is incomplete, retry with Firecrawl, on a server you run yourself. It is also the tool for whole-site crawls.
- Anything that needs the user logged in, such as shopping or work sites: the user's own browser,
  with the user typing any password. Claude drives it through Claude in Chrome; Codex uses its own
  Chrome control when it has one, and otherwise hands the task back to Claude. That browser is already the real person on their own
  connection, which is what the anti-detection tools try to fake.

Never use a service that holds the user's logins or watches their logged-in session for them
(Browserbase, "Agent Web" and the like), because a third party then has their accounts.
