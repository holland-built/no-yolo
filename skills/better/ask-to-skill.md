# Which skills fit which ask

A starting point for /better's first check, not the final word: always pick from the skill list
the session shows, because skills get added, dropped and renamed. Pick every row that fits, and
leave out a skill that would not change the work.

| The owner says something like | Skills to name | What each does there |
|---|---|---|
| build me X, add a toggle, write a script | `build`, loaded first | settles what it does, builds it, shows it working |
| this error, it crashed, a command fails, it's slow | `fix`, loaded first | reproduces, finds the cause, fixes, proves it |
| make this page better, it looks off, polish it, a page or button is broken with no error | `improve`, loaded first | tests at phone and desktop size, fixes, retests |
| a prompt to paste into another chat, make this prompt better | none | write the prompt and do not run it |
| redesign, rewrite the interface, new look, what should it look like, it looks generic | `site-design`, `better-interface` | `site-design` makes the pictures the owner picks from; `better-interface` reviews the built screens |
| dashboard, KPI page, NOC screen | `site-design`, then `build` if it is new | the look, then the working page |
| review the whole app, what's wrong with it | `better-interface` | one ranked list of problems |
| colours, fonts, spacing, animation, icons | `better-colors`, `better-typography`, `better-layout`, `better-motion`, `better-ui` | exact values for that one area |
| accessibility, keyboard, screen reader | `better-accessibility` | checks against WCAG |
| interface wording, error messages, labels | `better-writing` | copy that tells people what to do next |
| guide, report, email, summary for people | `write-doc`, `humanizer` | writes it, then strips AI tells |
| README, get the repo ready for GitHub | `github-readme`, `humanizer` | short README and a clean repo, then strips AI tells |
| a YouTube link | `watch-video` | watches and summarises it |
| a demo video, walkthrough, tutorial, in my voice | `demo-voiceover`, with `ui-demo` for pages with no sign-in | records the screen and narrates it in the owner's voice |
| a diagram, flowchart, architecture picture | `diagram-design` | branded diagrams as a picture or page |
| a chart, graph, dashboard numbers | `dataviz` | charts that read clearly in light and dark |
| split this across agents, have Codex do it, run it in parallel | `orchestration` | Orca workers for each part, results back here |
| research X, which is best, what's new in X, what do people say | `research` | a current answer with sources, saved to the notes |
| grill me, ask me your questions first, stress-test this | none: follow [questions.md](questions.md) | rounds of questions, then a decision note |
| what's on my list | none: open `~/AI/tasks.md` if it is there | the saved task list |
| the chat is long, pick this up later | `handoff` | writes the session down for a fresh chat |
| too long, shorter, just tell me what to do | `short` | redoes the last reply |
| I told you that already, again | `retro` | finds why a correction did not stick |
| instructions, a skill, CLAUDE.md, AGENTS.md, a memory note | `writing` | instruction files that work |
| clean up my skills, which do I use | `skill-audit` | what to keep, merge or drop |
| install a new skill from outside | `find-skills` | finds and installs it |
| lights, automations, the smart home | `home-assistant-best-practices`, with `build` or `fix` | the right way to write Home Assistant pieces |
| photos full, move pictures home | `photo-move` | moves them to the home photo server |

Some projects have skills of their own, which show up in the list only inside that project.

Commands only the owner can type never appear in the skill list, so /better cannot pick them: in
Claude Code, `/ship` and `/steward`. Mention one only when the owner would type it themselves.
