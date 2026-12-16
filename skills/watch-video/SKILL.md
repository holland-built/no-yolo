---
name: watch-video
description: "Use when the user types /watch-video (or $watch-video in Codex; once called claude-video) or gives a YouTube URL to watch, ingest, summarise or add to the Knowledge Base vault; \"just watch\" summarises in chat only. Writes the transcript, a source page, topic updates and the log."
---

# watch-video

Turn a YouTube video into knowledge the owner can reuse: its useful ideas, supporting evidence,
and connections to what they already know. Full ingest is complete when the transcript, source
page, topic changes and log can be read back; "just watch" delivers the answer in chat without
changing the vault.

With a YouTube link, run this metadata check first, before planning, vault checks or creating working files, because its answer decides whether the watch can continue.
If `yt-dlp` reports the video unavailable, private or removed, stop, report that result in one line with "cause unknown", and save nothing, because that response does not establish why it happened.

```bash
yt-dlp --no-playlist --skip-download --print "%(title)s\n%(channel)s\n%(upload_date)s\n%(duration)s\n%(id)s" "<URL>"
```

The Knowledge Base is the `Knowledge Base/` folder of an Obsidian vault. Read and write it only through
the `obsidian` MCP server, so every page lands in that one copy. Schemas and topic choices come only from
the live vault, because an old copy can send new pages to the wrong place. If the `obsidian` server is not connected,
say so and stop before writing to the vault ("just watch" still works).

## Modes

- **watch** (default) — full ingest: raw transcript + wiki source page + topic updates + log.
- **just watch** — read the transcript and summarise in chat. The vault ends the run exactly
  as it started. Use when the user says "just watch" or "don't save".

A bare URL, or a request that names no mode, means full ingest.

If the request has no YouTube link, ask for it and mention that adding "just watch" skips saving.
Run nothing until the link arrives, because the video is the input to this job. The link then
carries on as a normal run.

## Vault rules

`Knowledge Base/CLAUDE.md` in Obsidian owns the page schemas, the topic prefixes, the slug format,
and the ingest workflow, and `AGENTS.md` beside it is the vault's project page. Read both before
writing anything, whichever AI you are; Codex does not load `CLAUDE.md` by itself.

Everything below is the video-specific part, including the one naming rule that file does
not cover: video source pages are slugged `vid-<kebab-case>`, max 5 words.

## Metadata and transcript

Prefer real captions. Only fall back to Whisper if there are none — it is slow and the
log records which was used. Needs `yt-dlp` (`brew install yt-dlp`).

```bash
cd "<work>"   # a new folder for this run: the session's scratchpad when there is one
yt-dlp --no-playlist --skip-download --print "%(description)s" "<URL>"
yt-dlp --no-playlist --skip-download --write-auto-subs --write-subs --sub-lang "en.*" --sub-format vtt -o "%(id)s" "<URL>"
```

Read the description before the transcript. It often names the hosts and links every repo,
tool and sponsor, while the captions garble names ("Sub Box" for Subvox, "Monet" for Monid).
Take names, hosts and links from this video's description rather than earlier episodes of the
same show, because hosts and linked projects change between episodes.

If a `.vtt` appeared, `transcript_source: captions`. Strip the VTT timing/markup to plain
text with timestamps at paragraph starts.

If the caption download fails with `HTTP 429`, wait a minute and retry once. If it still fails,
read the transcript from the YouTube page in the owner's Chrome (Claude: Claude in Chrome; Codex:
its own Chrome control, or hand this step back to Claude when it has none). Do not add
`--cookies-from-browser` unless the user approved it in this session, because it gives the
downloader access to the owner's signed-in session. The tool names below are Claude in Chrome's;
use the matching read-page and run-script tools in Codex, or the available browser's equivalents.

1. Open the watch page in a new tab, click "...more" under the video, then "Show transcript", and
   wait about 4 seconds.
2. Read it with `get_page_text`, which returns every line with its timestamp in one call.
   `javascript_tool` cuts its output at about 1,000 characters and blocks text with a query string.
3. Join the lines into paragraphs of about 30 seconds and close the tab. In a full ingest, write
   the raw file as usual with `transcript_source: captions`; in "just watch", keep it in the chat.

If no captions exist (needs `whisper`, `pip install openai-whisper`, and `ffmpeg`, `brew install ffmpeg`):
```bash
yt-dlp --no-playlist -f bestaudio -x --audio-format mp3 -o "%(id)s.%(ext)s" "<URL>"
whisper "<id>.mp3" --model small --output_format vtt
```
Then `transcript_source: whisper`, and strip the `.vtt` the same way as captions, keeping the timestamps.

## Raw transcript — `raw/videos/vid-<slug>.md`

Write this file once and leave its contents unchanged so it remains the original evidence.
If the file already exists, read its `url`: the same video means it was ingested before, so say
so and stop; a different video gets a different slug to avoid overwriting another source.

```markdown
---
title: <video title>
source_type: video
url: <URL>
channel: <channel>
date_ingested: <today>
upload_date: <YYYY-MM-DD>
duration_seconds: <n>
transcript_source: captions | whisper
---

## Transcript

[00:05] ...
```

## Source page — `wiki/sources/vid-<slug>.md`

Follow the source-summary format in the vault's `CLAUDE.md`: frontmatter with
`type: source`, `source_type: video`, `date_ingested`, `raw_path`, `topics` (on one line, as
`[a, b]`), then `## Summary`, `## Key Claims`,
`## Connections`, `## Quotes`. Link only pages that exist; name everything else as plain
text.

Two additions that make these pages worth rereading:

- **`## Evidence`** — verbatim screen content, tables, file listings, commands. This is what
  makes a page useful six months later; a summary alone is not.
- **`## Worth Trying`** — only when the video contains something actionable for this user.
  Say plainly what to skip, too, so the owner can decide what deserves setup effort.

Promotional sources get their numbers checked, because a sales claim can otherwise become a
vault fact. Note where a claim contradicts something already in the vault, and say which source is more credible and why so conflicting claims remain visible to later readers.

## Topic connections and log

Revise the relevant pages under `wiki/topics/`, using the folders and prefixes the live vault's
`CLAUDE.md` defines, including homelab and hardware topics, so the video's subject is not limited
to AI or Home Assistant. Update the overview, key ideas, and any new tension in **Debates / Open Questions**. Add the source to that page's `## Sources` list and
bump `source_count` / `last_updated`, so later research finds the new evidence. Create a topic
page only if the subject recurs across sources; a single-source topic duplicates its source page.

Append to `log.md` so the ingest can be traced. `index.md` needs no edit: its Sources and Topics
tables are Dataview queries that pick the page up from its frontmatter.

```
## [YYYY-MM-DD] video | <Title>
- wiki/sources/vid-<slug>.md
- <the most transferable idea, or why the video was thin>
```

## Reply

The owner scans the chat to decide what is useful. Lead with what the video was and its best
idea, followed by whether it changed a topic page or contradicted the vault. If the owner named
a goal or machine, end with how the video applies to it, so the answer serves the actual request.

The steps here are how you work, not a plan to recite; when blocked, give the blocker and what
happens after it, because fallback chains and housekeeping do not help the owner clear it.

When the video is a list of tools, repos or skills, the report names every item, one numbered table row
each: the item, what it does in plain words, and whether the user can use it on this setup (yes,
no, or only if, with the reason). Each item gets its own row because a grouped row hides exactly
the item the owner might want. This takes precedence over any general limit on table rows.

## Housekeeping: prune old tool news

Full ingest only: skip this section without mentioning it in a just-watch run, because that run adds no vault files to maintain.

The pruner edits files, so it runs where the vault's files live, and the `chown` hands
the files back to Obsidian's own user; without it Obsidian cannot save those pages again.

After every completed full ingest, run the pruner; skip housekeeping when no ingest happened,
because a blocked watch has added nothing to maintain. Tool-news videos go stale within weeks, and the vault's own
rule lets their raw transcript go once stale, with the source page staying so every link resolves.
It only touches videos ingested more than 30 days ago and tagged only to `tool-*` topics. It is a
dry run unless given `--apply`, backs each file up first, and logs a `prune |` entry in `log.md`.

The order matters because the second command deletes transcripts:

1. Run it plain to list candidates. If it says there are more than its limit (5), tell the user
   and stop; keep the limit in place so the deletion stays within its safeguard.
2. When it lists candidates within the limit, run it again with `--apply`. Leave skipped files
   alone, because a skip means the script did not establish that the file is safe to prune.
3. Report the number of transcripts pruned so the owner can see what changed.

`<this skill>` is the folder this file is in.

```bash
# list the old tool-news transcripts that could go, changing nothing
ssh <notes-host> 'python3 - "<vault>/Knowledge Base"' < "<this skill>/prune_stale.py"
# do it: back up, null the raw path, delete the transcript, log it
ssh <notes-host> 'sh -c "python3 - \"<vault>/Knowledge Base\" --apply && chown -R <obsidian-user> <vault>"' < "<this skill>/prune_stale.py"
```

## Working files

Leave the vtt, mp3 and txt files in `<work>`; they need no delete step.

## Done

- In "just watch", the chat answers the request and the vault is unchanged.
- For a new full ingest, read-back through `obsidian` finds the raw transcript with timestamps and
  provenance, the source page in the vault's format, relevant topic updates and the log entry.
  Linked vault pages exist and the new page's frontmatter has the fields the Dataview tables query.
- The report identifies the useful idea, topic changes and conflicts. A list video has a
  numbered row for every item, with its use and whether it works on this setup.
- The pruner's output and log agree with any reported removals. A missing connection, transcript,
  or blocked prune is reported as incomplete; the frozen Mac copy and skipped files are untouched.
