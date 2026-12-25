---
name: site-design
description: "Use when the owner asks for a mockup, mock up, mock-ups, options or a redesign, asks what something should look like, or wants a new look or layout for a page, website, app screen, dashboard, status or NOC page. Also loaded by build and improve whenever the look needs a pick. Shows several full-size pictures on one page for the owner to pick from, and builds the one the owner picks. Not for adding a feature, page or number (build), a screen that is cramped, busy or unclear (improve, which comes here if it needs a new layout), PowerPoint slides, or a chart inside a document."
---

# site-design

Give the owner distinct, readable design choices on one page and, once the owner picks, a
usable screen that matches the pick. The owner decides by looking, not by reading; full-size
pictures and a comparison with the built screen make that decision visible and checkable.

The owner's pick is the go to build, even when the job began with "don't code", "show me options" or
"can we?", because asking again for "build it" makes the owner say it twice. Until the pick, those
asks end with the pictures and nothing is built.

The look is the owner's pick, not the AI's and not a second model's. Every other choice along the way is yours.

## When pictures come first

Any change to how something looks starts with pictures, within minutes, before the real code. A rough
picture seen early is worth more than a finished one seen late, because the owner steers by looking.

Do not ask the owner to pick before the pictures exist, because the owner decides by looking.

No round of pictures is needed for a change that only affects behaviour, for putting back a look
already approved (cut-off text, a broken layout, a missing button), or for a detail inside a pick that
is already settled. A visual choice the picked picture does not show gets a small picture of its own.

The owner's words say what is wrong, not how to fix it. "Too busy" may mean fewer things, not
smaller ones. Check the real screen for the cause and wherever it recurs, so a literal interpretation
does not make the page harder to use.

## Where the look comes from

**An app that already has a look keeps it.** Its own colours, type, controls and design notes win, and
the choices differ in layout and structure. A new look for an existing app happens only when the
owner asks for one. A company's brand wins the same way, because one redesigned screen should
still belong to the app or company.

**Otherwise the look is open.** There is no default font, palette or theme.

A brand-new page with no app yet gets light mode only unless the owner asks for dark, because there is no existing dark look to preserve.

- **Ideas:** [Awesome Design](https://github.com/VoltAgent/awesome-design-md), written-up looks of
  real sites. Its `README.md` lists them. The full notes for one are at
  `https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main/design-md/<folder>/DESIGN.md`.
  Choose the examples yourself, a different one behind each choice, for a reason that fits this
  page's job. Take the idea (spacing, density, type, colour balance), not the company's name, logo
  or pictures. Many of those sites use styles from the avoid list below; leave those parts behind.
- **Parts and spacing:** Astryx, Meta's open-source set of screen parts. What to take from it, with
  or without installing it, is in [references/astryx.md](references/astryx.md).
- **Charts:** the Big columns style, unless the app has its own approved charts. The question decides the kind of chart. Rules are in
  [references/dashboards.md](references/dashboards.md#charts), with a working example in
  [references/big-columns.html](references/big-columns.html). Colours come from the page being designed.
- **The subject itself:** put in a detail that could appear on this page and no other: its real
  units, its own words, the way its field draws things. For a home dashboard, show a checked service hostname or VM count in the picture, keeping the privacy rule below. This is what stops a page looking generic.

When the owner gives a screenshot or a link, work out what to take from it and what to leave, and
say in one line what carries over and what is left. Do not ask for one, because that hands the owner a chore.

**Clean and readable wins over clever.** The owner picks the calmest choice and turns down busy ones.
Body text is 16px, or 14px on a dense screen, with 14px as the minimum. Chart labels may be 12px. Little
scrolling, parts that match each other, nothing extra. One thing may be bold; everything round it stays quiet.

## Styles to avoid

The owner spots these at once as made by AI. Leave them out unless the app's or company's brand already uses them:

- a cream or off-white background, or a terracotta accent colour
- a near-black page with one acid-green or bright orange accent
- one italic or coloured word in a headline
- "01 / 02 / 03" labels, unless the content really is a sequence
- small ALL-CAPS labels above headings, or monospace labels
- pill-shaped buttons, or an arrow (character or icon) in button text
- identical rounded cards with the same grey shadow, and gradient washes as decoration
- a side list where the current item is only a slightly lighter rounded row
- one grey outline on every secondary button, with plain text inside it
- the same bold heading over a small grey caption on every block
- a large account or customer name above each item in a list; the item's own title leads, with the name under it at body size
- a dark label block at the left end of a strip, with the content in plain columns to its right
- every section fading and sliding up as it scrolls into view
- a different colour for each topic, card or section title ("froot loops", 2026-12-21); one colour, with sections told apart by space and light against dark
- a large summary: a strip or row of big numbers, stat tiles or a KPI banner, even as one choice among several. The owner never likes them ("never again", 2026-12-21), because they repeat the page and take its space; a number stays at normal size beside its own label

The owner adds to this list and will say so; do not ask after a build whether to ban something.

## Make the choices

If the real screen is missing from the given path, search `~/AI` and Obsidian `Home/Apps and servers` before asking for its location, because the pictures need the actual screen rather than a guessed replacement.

Three choices is usual, and five is the most, because past that they stop being different. Make them
differ in what decides the page: the layout, how dense it is, what leads, what is left out. Three
recolours of one idea are one choice.

Build each in a private copy of the real screen, never on the live one, so previews do not change
the app the owner uses. Keep its real header and menu, with data as full as the real thing; the
longest real names and fullest lists expose layouts that do not fit. Anything that leaves this
Mac or that other people can open replaces customer names and private details with made-up text
of the same length to avoid disclosing private information.
Look up missing facts; label invented values "sample numbers" on the picture and in the reply,
because a made-up number looks real. A finished screen uses "No data" instead of invented numbers.

Motion waits until a choice is picked, because it hides a weak layout. The exception is a page whose point is the motion.

For a dashboard, KPI row, status page or anything made of numbers,
read [references/dashboards.md](references/dashboards.md) before drawing.

## Show them on one page

Copy [references/compare-page.html](references/compare-page.html) next to the pictures and fill in
the list at the top of its script. It already does what the owner has asked for:

- All the choices are on one page that fills the window and never scrolls sideways. The pictures sit
  side by side when each stays at least 1200 wide, and stack at full width otherwise, because small previews cannot be judged.
- The recommended choice is first, marked, with its reason in one plain sentence. The current version, if there is one, is last.
- Each decision is a lettered section with numbered choices (A 1, A 2, B 1), picked by clicking. A bar keeps
  the answer in view, with a box for a comment and a button that copies both. Typing "A 1" in the chat counts too.
- The same page switches every picture between desktop and phone.

Keep each round to the decisions that matter now, two or three sections at most, so the owner can
compare them without losing track of what needs a pick.

Take the pictures from the running choices with a browser at 1440 wide and 390 wide, full page, at
double sharpness. Include dark mode when the app has it, so the owner can judge every supported look.
Inspect each captured picture before showing it, so a failed capture is not presented as a design.

Keep all of it in the project's `mockups/` folder, with `mockups/` added to the project's
`.git/info/exclude`, because pictures of real screens can hold customer details and some projects are
public. Save over the same file names each round instead of deleting, since a delete stops the owner with a pop-up.

### A second look first

Whoever made a design judges it worst, so a different AI sees the pictures before the owner does. It
gets the pictures and the page's purpose, without the code or your opinion biasing the check:

> Here are options A 1, A 2 and A 3 for <what the page is for>. Are any two too alike to be a real
> choice? For each, which part looks AI-generated, cluttered or hard to read, and where? Which styles
> on this list appear? <the avoid list, minus what the brand uses>. "None" is a fine answer. Do not pick a winner.

Put the question in a file and use the `build` skill's command, described in
[other-ai.md](../build/other-ai.md), with one `--image` for each picture. Use `claude` in place of
`codex` when you are Codex. `<build skill>` is the `build` skill's folder, beside this one, and `<work>`
is a new folder for this run, written as a full path:

```bash
python3 "<build skill>/scripts/other_ai.py" codex "<work>/question.md" --image "/full/path/a1-desktop.png"
```

Use one round of fixes and retake the affected pictures, so the owner gets an early look instead
of waiting through repeated design reviews. This picture look is its own stage; the limit in
[other-ai.md](../build/other-ai.md) applies to the final review of the built screen, not to it.
When `build` or `improve` loaded this page, this look is the picture look they ask for, so the
pictures are not reviewed twice. If the other AI is missing or fails, show the choices
and say nobody else checked them; a missing check is not approval. The pictures leave this Mac, so any that show
customer or private details are retaken for this step with made-up names of the same length. If that is not possible, skip it and say so.

### Hand it over

The steps above are how you work, not what you tell the owner; before pictures exist, give only the options you can support and any missing prerequisite, because reciting styles, file handling, review or capture steps gives them nothing to judge.

Open the page for the owner, or give its link. The reply is short: the link, the recommended choice and why, and that the next step is their pick. Building waits for that pick so the result
follows their decision; work that does not depend on it can continue.

## Build the pick

The picked picture is now the specification, and it wins over your later ideas. A pick that mixes
choices ("A 1 with the top of A 3") gets one combined picture first, so the specification shows
the actual combination.

- Anyone helping with the build gets the picture and their part of it, so their work matches the
  same specification.
- Build with the app's own parts and the least code that does the job, because the owner keeps this
  code and is not a programmer. Change only the screen being designed, and take out of the real files anything only the other choices used.
- Write down the colours, type, spacing and corners of a newly picked look in the project's design
  notes, or a new `DESIGN.md` there if it has none. With no fixed house look, this is what keeps the next screen matching.

The built screen and picked picture go side by side at the same size, because the agreed design
is the measure of the build. Differences in layout, order, size, spacing, colour or controls are
faults to fix; real data in place of samples and slight font smoothing are expected.

To put a number on versions, run `python3 scripts/score.py "<what the screen is for>" today=/full/a.png new=/full/b.png`
(beside this file). Codex and Claude each score them twice without knowing which is which. Use pictures of the same size and
content. A gap under 0.5 is a tie, and the number only ranks versions; the owner's pick decides. The pictures leave this Mac, so
the privacy rule for the second look applies.

## Check it works

A picture judges the look. These find what it hides, and they run after the last change, in a real
browser where the owner uses the screen. After a later small fix, rerun only the checks that fix
could affect, plus the three-width look, and say which were carried over, because a full walk after
each small fix finds nothing new. Passes on parts that did not change stand, as the project's
`## Proven` list records, except that a risky or shared change gets the full run again and a new
symptom means re-check:

- 1440 and 390 wide, and once at 320: nothing cut off, nothing overlapping, no sideways scroll
  (`document.documentElement.scrollWidth` is no more than `innerWidth`), in light and dark if the app has both.
- The longest real content, and the empty, loading and error states. The empty one says what will
  appear and how to get it. An error says what went wrong and how to fix it.
- Every link, button and field on the screen does its job by mouse, by tap at phone size and by
  keyboard alone, and the browser console shows no errors.
- Everyone can use it: real buttons and links, a visible focus ring, a label on every field and icon-only
  button, `alt` on pictures, zoom left on, motion that respects `prefers-reduced-motion`, text contrast
  of at least 4.5 to 1, and 3 to 1 for field edges and chart marks, measured. These get cut first when code is shortened, and nobody notices until someone is stuck.
- The words are plain and say what happens: "Save changes", not "Submit". One name for each thing.

If `better-interface` is installed, load it through the harness's skill tool or read its `SKILL.md`,
and fix everything it marks `HIGH` on the finished screen, because a mockup can hide usability faults.
A fix that changes the picked look needs a changed picture shown to the owner before that part is
built, so the visual decision stays theirs.

**A different AI checks the finished screen** too, with the picked picture, the finished one and the
changed code, before it is called done. A fault can come in during the build that no mockup shows. A
one-line fix does not need it, unless the change can lose data, touches permissions or shared code,
or fixes a fault that came back; those always get it and a full re-run, whatever the size. This is
the final review cycle, so the limit in [other-ai.md](../build/other-ai.md) applies here. When
`build` or `improve` loaded this page, their one final outside check covers the finished screen, with the picked picture added to that same call, so this page does
not order its own; two reviews of the same screen spend the usage limit twice.

A browser at phone size is not the owner's phone. Say so when something only the real phone can show, such as video or the Home Assistant app, was not tried.

Sources and licences are in [references/credits.md](references/credits.md).

## Done

- The owner picked from full-size pictures on one page, or the reply says the pick is what it is waiting for.
- Once the owner picked, the built screen was put beside the picked picture and matches it.
- For a build, the checks above ran after the last change or were carried over for unchanged parts, the reply says which, and any that did not run are named.
- Nothing on the avoid list was added, and nothing outside the designed screen changed.
- The reply links to the choices or the live screen and says what changed in a sentence or two. A requested build with an unmet check is reported as unfinished or unverified.
