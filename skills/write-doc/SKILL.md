---
name: write-doc
description: "Use when the user wants a document a person will read: a guide, quick start, report, status update, email, SharePoint or hub post, leadership summary, customer one-pager, README as a PDF, or handoff notes for a tool's next owner; or says write a guide, draft an email, make this doc shorter, or hands over notes. Load it before reading the project. Not for GitHub READMEs (github-readme), interface copy (better-writing), AI instruction files (writing) or session handoffs (handoff)."
---

# write-doc

Create a document its reader can act on: follow a guide, make a decision from a report, or take
over a tool without reconstructing the author's intent. It is ready when the rendered draft is
usable in its intended format, instructions have observable results, and findings trace to the
supplied evidence. Report any check that could not be made.

If `private.md` sits beside this file, read it first. It holds this machine's house examples,
brand colours and extra keep-out rules, and wins over the general defaults below.

## Who reads it

The readers are colleagues, leadership, customers, and whoever maintains a tool next. They open
the document once, in a hurry, often on a phone or printed, and decide from the first screen
whether it is worth their time. Everything below follows from that reader.

Before drafting, settle who this reader is, what they last saw or were told about the subject, and what
the draft would assume they know. Take it from the request, the notes or the earlier thread, start from
there, and explain only what is new to them, because a draft aimed at the wrong reader repeats old news
or uses terms they do not have. Say the three answers in one line with the draft, marking a guess as a
guess, and ask only when the answer would change the document.

## The first screen

The title says what the thing is and who it is for ("Pipeline agent: quick start"). The next
part says what it does, links to it, and gives the time it takes when that has been measured
("Setup takes about 2 minutes. There is nothing to install.").
A report or update opens with its conclusion instead. A reader who stops at the opening should still
know what to do or what was found.

## Shape by type

The shape serves the reader's task. These patterns keep setup instructions, decisions and
requests easy to find; use the one that fits the document.

| Type | Opens with | Body | Length | Ends with |
|---|---|---|---|---|
| Guide or quick start | What + who, link, measured time | "Set up once", then everyday steps, then a picture section | About one printed page plus pictures | "Stuck?" and who to ask |
| Report or update | The conclusion | What was found; a table of what was tested and numbered suggestions when the source has them | 300 to 600 words | Any estimate, with its caveat |
| Email | Subject line that names the ask; first sentence gives the conclusion or status supported by the notes, so the reader sees the point immediately | Two short paragraphs of context, then numbered questions or asks | As short as it can be | Any reference ID, then "Thanks" |
| Intranet post | What it shows, who it is for, how long | Details the reader needs to use it | Short | Attachments table |
| Intranet list item | A summary the reader can recognise in the list | An access note when the link is private | One sentence each | n/a |
| Leadership doc | The recommendation | Evidence, Barriers, Recommendation as bullets | One page | The ask |
| Customer one-pager | "Prepared for [customer]" | Formal, branded, the customer's situation and the proposal | One page | Next step and contact |
| Maintainer handoff | What it is and where it lives | Bullets, column tables, how to run and change it | As needed | Known limitations |

## Make the reader's task easy to find

Published documents (posts, guides, a README turned into a PDF) follow the same style as a good
GitHub README (see the `github-readme` skill), because the readers are the same hurried people.

- **A table wherever things are compared or listed**: commands (Command | What it does), keys or
  files (Key | Saved in | Used for), choices (Status | Means | Do this), troubleshooting
  (Symptom | Cause | Fix). Columns need to remain readable on a phone and in print; prose
  comparisons hide the one row the reader came for.
- **A numbered quick start** that takes the reader to a working result. Optional settings and
  reference material belong later, so the reader can finish setup without detours.
- **Reference material folded or moved out of the way**: every setting, what each count means,
  notes for whoever changes the scripts. Fold it into a collapsible section where the format has
  one (a README, an HTML page); in a post or PDF, move it to an appendix at the end or into an
  attached file. The first screen stays for the reader doing the job today.
- **Warnings stay visible at the step they apply to**, never inside a folded section or appendix.
  A reader who never opens the reference still has to see them.
- **Each fact said once.** A command list, a key location or an explanation lives in one place,
  and anything else that needs it points there. The typical cut: separate "Before you start" and
  "Run it" sections, plus steps repeated further down, become one "Set up once" list and a short
  command table.

## Before editing an existing document, measure it

Show the user a table before changing anything, then wait for a go:

| Section | Lines now | Lines after | What gets cut or moved |
|---|---|---|---|

Include a total row. A cut to a published page is easier to judge as a plan than as a finished
diff, and the user may want to keep a section the numbers say to drop. Count lines in the source
the user edits (the HTML or markdown); for a page with no local source, count paragraphs and say
so.

## Steps, tables and pictures

A step is one action, with the button or menu name in bold and the click path written out
("click your name at the bottom left, then **Settings**"). Each step says what the reader should
see after it ("Every line should say **working**"), because a reader who cannot check a step
does not know whether to keep going. A command sits in its own copy block with a one-line
comment above it saying what it does, because the reader copies the line and the comment
travels with it.

A warning sits beside the risky action and gives its reason ("Attach only the .json file, never
the report's .html: the report holds passwords."). A warning at the top gets skimmed past before the reader
reaches the risky step.

Pictures go in their own section, cropped, with alt text that says what is on screen. Every name in them is invented
("Example Account Inc") so examples do not expose real people or customers. Label invented
examples as examples, and never invent a finding, number or quote: a made-up result in a report
is a false statement with the user's name on it.

For a paste-ready email, the draft in chat is the shown draft; no separate render or visual-style
review is needed, because the deliverable is text to paste into the mail app.

## Look

Internal documents use one plain sans-serif font, one dark accent colour for headings and a
white background. Customer-facing documents use the
company's brand. A company template's own fonts and colours win over both, so the document matches
the company's other material.

The styles to avoid in the `site-design` skill ([SKILL.md](../site-design/SKILL.md)) apply to every document, with its
exceptions, because they are what make generated pages look generated.

## Keep out

- Customer names, domains, deal sizes and call details in examples, samples or anything public
  or shared outside the user's team and that customer, because a document travels further than
  its first reader. Internal emails to the user's own team may name the customer.
- Actions or attribution the notes do not state: "the case is open" does not mean "I opened it",
  because changing who did what invents a fact in the author's name.
- Secrets, keys, passwords and anything a security report says about a customer's credentials,
  because sharing the document would also share access or sensitive security findings.
- Talk about how the document or tool was made with AI, sales language, filler intros, emoji and
  exclamation marks, because the reader came for the facts.
- A customer one-pager names its own customer and nobody else's.

## Hand-offs

Run `humanizer` over the prose last, before showing the draft, when installed; never defer it as
a next step for the user, because the draft they see should already have the wording pass. (Claude: Skill tool; Codex: open its `SKILL.md`).
Use the available Word or PowerPoint skill (`docx` or `pptx` where those are their names) for
those formats, and `github-readme` for READMEs in a repo, because they hold the format's own checks.
A deck keeps its company template, and gets a dated backup before any edit so a bad edit can
be undone: a copy named
`<Deck> - backup YYYY-MM-DD <reason>.pptx` in a `backup/` folder beside the deck. Older backups go
only through the deck skill's clean-up, which asks first.

The checks above are how you work, not a to-do list to append to the draft; report only a real
blocker or unchecked part, because the owner needs the document rather than its production plan.

## Done

- Open the rendered draft in its intended format. Its opening identifies the audience and task
  or conclusion; its shape fits the type above. Tables are readable, reference material is out
  of the reader's path, warnings stay at their steps, and facts are not duplicated.
- Guide steps have one action and an observable result. Where a safe trial is possible, compare those results with a trial
  using sample data; for reports, trace findings, numbers and quotes to the source material.
  Any instruction that could not be tried or result that could not be checked is labelled.
- Pictures have alt text and labelled invented examples; the draft contains nothing from the
  keep-out lists. Its look matches the applicable brand or template, with no banned style.
- For an existing document, the user saw the section-by-section lines table and said go before
  editing. Any deck edit has its backup in the specified folder.
- `humanizer` ran when available, and the user has seen the draft before sending or publication,
  because it will speak in their name. Missing checks are reported rather than counted as passes.
