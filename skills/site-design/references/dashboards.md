# Dashboards and numbers

Contents: What the screen is for · Layout · Numbers that can be trusted · Colour · Few words · Charts ·
Every state · Reviewing one · Checks before showing it

For dashboards, Overview and status pages, NOC screens, KPI rows and any screen made of numbers.

## What the screen is for

A dashboard answers one question at first glance ("is the network OK right now?"), shows what needs
attention, and puts the fix one click away. Anything that does none of these goes.

Before drawing, write down the one question, the three to six numbers that answer it, what counts as a
problem as a number ("over 90% full", "down over 5 minutes"), and what the reader does about each.
The checks at the end use this list.

## Layout

- The answer and the problems fit on one laptop screen (1440 × 900) without scrolling. Details may be lower down.
- Most important top left. A usual order: title with time range and "updated", key numbers, the view where problems show, breakdowns, recent activity.
- Key numbers: no strip or row of big numbers, because the owner never likes large summaries (2026-12-21). Put a number that matters at normal size beside the thing it describes, with its unit and one comparison. Clicking it goes to its details.
- Cards in a row are the same height and hold a similar amount. A half-empty card is merged or moved, not stretched.
- A problem shows where its data is, with the action beside it, not in a sentence somewhere else.
- Clicking a row opens its details beside the list, so the reader can go down a list of problems without losing their place. On a phone the details fill the screen with a Back button.
- On wide monitors the page uses the space, with more columns. On a phone the cards stack, small drawings may go, and names and numbers stay whole.

## Numbers that can be trusted

The owner acts on these, so a wrong or misleading one does real damage.

- A number shown twice agrees everywhere.
- Each comparison covers the same length of time, and says what it compares with ("vs same hours yesterday").
- A count that was under about 5 before shows as a plain "was 1", not "down 100%".
- Missing data never looks like zero or "all fine". Show "No data" or "Not checked", the cause if it is known, and the step that fixes it.
- A period still running is drawn as a dashed outline and is not compared with a full one as if it had dropped.
- A limit line is drawn only where someone set a limit. An event mark is drawn only for something recorded, and never claims it caused anything.

## Colour

- Colour means a state. Healthy is quiet, and amber and red are only for what needs a look. If much of the screen is bright, nothing stands out.
- Each state also has a word, icon or shape, because red and green alone are lost on colour-blind readers.
- Up or down is coloured by whether it is good. More errors is red even though the number rose.

## Few words

On screen: names, numbers, units and short labels in words a US network engineer says out loud. The
owner turned down jargon ("Estate") once already. A longer explanation goes in a tip.

Every tip opens on hover, on keyboard focus and on tap, and closes on Escape. The label stays the
control's name and the tip is its description (`aria-describedby`). Anything the reader must know to act is on the screen, not only in a tip.

## Charts

If the app has an approved chart list, use it. When nothing on the list fits, add to the list first, with a picture, so one page does not drift from the rest.

Choose by the question:

| The question | Draw |
|---|---|
| How did a count change over time? | Columns, one per period |
| How did a rate or level change? | A line; over about 4 lines, small charts side by side on one scale |
| Which is biggest? | Ranked sideways bars |
| How does the total split, or how many are healthy? | One wide split bar; over about 6 parts, ranked bars with "Other" |
| How close is it to the limit? | A bar with a line at the limit, not a dial |
| Was each service up? | A strip with one block per period |
| When or where does it bunch up? | A grid of shaded squares, worst ones strongest |
| Are two measures related? | Dots; under about 10 items, a table |

One unit per chart. Two units get two charts over the same time, since a second scale makes unrelated lines look linked.

### Big columns style

The owner's chosen chart look. [big-columns.html](big-columns.html) is a working example to copy from; it needs no library.

- Wide solid columns filling about 86% of their slot, at most 48px wide, with rounded tops.
- The number is printed on each column, so nothing needs a hover and there are no grid lines. Full numbers (244,545) when they fit, short ones (245K) when they would touch. If even those crowd, print the highest and the latest.
- The newest column is bright and the older ones are a quieter step of the same colour.
- One big number above the chart when there is a headline. When a chart has two parts, their two totals are the key.
- States are one wide split bar with the count, name and share under each part, not a ring.
- A period with no reading keeps its place and says "No data", or shows a dash where the words do not fit. A total that includes it says it is incomplete.
- Columns start at zero.
- Charts scale with their card instead of using one fixed size, so the same chart fits a roomy app and a dense one: the plot is a third of the card's width, between 80px and 240px, and each column fills 86% of its slot. Redraw when the card changes size. Text does not scale: big number 26px, totals 16px, labels 12px, so it stays readable at every width and under browser zoom. The split bar stays 28px and sideways bars 8px. Three cards to a row on a laptop.
- Colours come from the page. Each chart mark is at least 3 to 1 against its background. State colours are not reused for ordinary series. Past about 4 colours, label the parts directly.
- When the page has no chart colours of its own, use the owner's series colours (picked 2026-12-10), in this order, because blue against orange is the pair colour-blind readers separate best. Colour alone carries the first 4 in light and the first 6 in dark; past that, add a label, shape or dash. Light slot 7 looks like slot 1 to a colour-blind reader, so never pair them without labels. Over 8 series, keep the top 7 and fold the rest into "Other".

  | Slot | Light | Dark |
  |---|---|---|
  | 1 | #0071E3 | #2997FF |
  | 2 | #C2570C | #F0883E |
  | 3 | #12305F | #D9E8FF |
  | 4 | #0A7E8C | #1E8A96 |
  | 5 | #7A5230 | #FFB86B |
  | 6 | #C2338B | #5E6AD2 |
  | 7 | #8250DF | #F472B6 |
  | 8 | #5B6B7F | #2CC5C5 |
  | Other | #86868B | #62666D |

  States use the status colours with an icon or word, never these: success #198100 / #64AF4C, warning #8A6A00 / #FFCE2F (the bright one needs a #8A6A00 outline in light), error #C9303A / #FF705D. Slots 2 and 5 look like warning and error to colour-blind readers, so keep them out of state charts.
- The chart has a text summary for screen readers: what it shows, the highest, the latest.

## Every state

Design these with the screen, because a layout that works full often breaks empty:

- **Loading:** blocks the size of the final content, so nothing jumps.
- **Refreshing:** old numbers stay, dimmed, until new ones land. Never a flash of zeros. A slow old answer never replaces a newer one.
- **Error:** one note for the page, not the same message in every card.
- **Empty or not set up:** what will appear here and the step that gets it. Never "all clear".

## Reviewing one

When asked what is wrong with a dashboard, look at the whole screen first: layout, buttons and colour
as well as wording. Then give a one-line verdict, what works, and the faults, worst first: numbers
that disagree or mislead, then whether the eye lands on the problem, then clutter and repeats, then polish.

Common faults: two names for one thing, a card repeating a number shown above it, a dial, a ring with
two parts, two scales on one chart, the worst square being the palest, a sentence under every number, a row of identical buttons.

## Checks before showing it

1. **Known totals.** Work out the expected answers for a small fixed set of data outside the
   dashboard's own code, then compare every tile, chart, table and tip with them. Pictures catch a broken layout, not
   three parts agreeing on the same wrong number. For a screen that will be kept, make it an automatic test.
2. **One-second look.** Glance at the whole picture. The eye lands on the answer or the problem, not on a logo or a healthy number.
3. **Messy data.** Zero days, one huge spike, a missing day, the longest names. Nothing overflows, and no "NaN", "-0%" or "1 servers".
4. **Colour-blind view.** With the browser's colour-blind simulation or in greyscale, every problem can still be found.
