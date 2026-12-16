# Astryx: parts and spacing

Astryx is Meta's open-source design system (MIT, in beta, React 19 and up). Docs:
<https://astryx.atmeta.com>. Code: <https://github.com/meta/astryx>. Checked 2026-12-14 at version 0.7.25.

It guides how parts are built and spaced. It does not choose colours or fonts: those come from the pick.

## Looking something up

```bash
npx @astryxdesign/cli search "<what you need>"
npx @astryxdesign/cli component <Name>
npx @astryxdesign/cli docs <topic>
```

Use the full name `@astryxdesign/cli`. Plain `npx astryx` fetches an unrelated package unless the
project already has Astryx installed. The same pages are on the docs site.

## Using it

- **The app already uses Astryx:** use its part before writing one. Set the picked colours, corners and type in a theme, not on each part.
- **A new React 19 app:** Astryx is a good starting point. Installing it adds a package to the app, so check first whether the app's owner scans new packages.
- **Anything else (plain HTML, an older app, a Home Assistant page):** do not install it. Follow the rules below with the app's own parts.

## What to carry over

- **One spacing scale in steps of 4px:** 4, 8, 12, 16, 20, 24, 32, 40, 48, with 2 and 6 for tight spots. Small steps inside a part, 16 to 32 between sections. A size off the scale usually means the layout is wrong.
- **Corners by job:** one size each for small inner pieces, controls, cards and large panels, growing in that order. A rounded piece inside a padded rounded box uses the outer corner minus the padding.
- **Frame first:** decide the page's regions (menu, header, main, side panel) before filling them.
- **Rows for dense data, cards for separate things.** A list of 40 servers is a table with thin dividers, not 40 cards. Not every section needs a box.
- **Badges only for counts and fixed states,** never as decoration.
- **Names for jobs, not values:** "main text", "card", "accent" as CSS variables, so light and dark switch in one place.

Astryx's default look has pill-shaped pieces. The avoid list in `SKILL.md` still applies to buttons.
