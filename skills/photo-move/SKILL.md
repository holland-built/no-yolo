---
name: photo-move
description: "Moves a Google Photos library to a self-hosted Immich server and cleans an Immich library (duplicates, look-alikes, screenshots and junk, bursts, long videos) without losing a photo. Use when the user types /photo-move (or $photo-move in Codex), says move photos off Google, Google storage full, Takeout to Immich, or asks to clean up, dedupe or empty the trash in Immich. Not for one photo or for photo editing."
---

Move the family's Google Photos into Immich, or clean the Immich library, without losing a photo.
The owner is not a programmer and is doing this for a family member whose photos cannot be
replaced. The work should free storage and leave a usable library without months of hand-picking.
The export hashes, saved review lists and a phone-to-Immich upload prove the requested work is done.
Read [scripts/README.md](scripts/README.md) before starting; it supplies the commands, account
checks and logs used to move and verify the files.

Use only the phases the request names; a move-only request does not call for cleanup questions
or passes, because moving a library is not permission to curate it.

The steps and past failure details below are how you work, not the owner's plan; report the
requested outcome, actual blockers and safety decisions, because a replay of the mechanics hides them.

## Account and backup

Establish whose account it is, the Immich server and that person's Immich user, where the backup
copy of the export goes, and whether the person's phone still backs up to Google. These identify
which library can change and which copies a deletion could reach; ask the owner for missing details
together. The API key for the person's Immich user is made by the owner in Immich and saved to
a file on the server; read it from that file and never print it, because it opens the whole
library.

## Moving the photos

**Copy first, delete last.** Google is deleted only after every file is proven to be in Immich,
because Google is the only copy until then.

- Takeout: Photos only, .zip, 10 GB parts, one export. Google's "GB" is GiB, so the real size is
  about 7% bigger than shown. Download links last a week. Clicking a part by script often sends
  nothing; one real click per part works, and Google asks for the password again every so often.
  Download in batches if the Mac cannot hold it all.
- Keep two copies of the zips (backup share plus the Immich server's import folder), SHA-256
  compared, before deleting any Mac copy. The backup copy stays at the end; the import copy can go
  once the library is verified.
- Import with immich-go under the person's user (no time limit; the full run took hours), with an
  API key that cannot delete assets, because its "upgrade" of a same-named file deletes the older
  one. Its report is not proof: "server asset upgraded" replaced same-named files and dropped distinct
  photos. Proof is the verify script, which matches the SHA-1 of every photo and video in the zips
  to Immich, then uploads whatever is missing. A match that sits only in Immich's trash does not
  count, because emptying the trash would erase it.
- Times: immich-go's sidecar times were read as UTC, so many photos landed 4-5 hours late. Fix
  dates when a copy is found shifted, and expect clock-shifted copies in the duplicate passes.
- Photos that exist elsewhere (iCloud, email attachments, albums friends shared) are not in the
  Google export. Ask, and add them the same way.

## Deleting from Google

Deleting in Google Photos also deletes on a phone that syncs to it, so in this order:

1. Turn on Immich app backup on the person's phone and see a new test photo arrive before turning
   Google Photos backup off, so new photos always have a backup. Then turn Google Photos backup
   off (or remove the app) on every signed-in phone and tablet, and check Locked Folder.
2. Export and verify photos taken after the original Takeout before asking the owner and the
   person to say OK to the list, so their approval covers the complete set to be trashed.
3. Trash 10 recent photos from the approved list in Google as a test; the person checks the phone
   still has them.
4. Trash only the approved list that the verify script proved is in Immich; anything newer stays
   out until exported, verified and approved too. Scripted batches run in the owner's
   browser and stop on any "permanently" prompt.
   Storage drops at once; Google empties its trash by itself after 30 days, so leave it.

## Cleaning the library

The owner wants this automatic: no picking photos one by one. Run every pass across the whole
library, put the results in front of the owner as pages they can answer in letters and numbers,
then act on the answer. Each pass moves photos to the Immich trash only, through the trash script,
which skips favorites, photos in albums and other people's photos, and logs every id first so it
can be undone.

Run these passes in this order:

| # | Pass | Rule |
|---|---|---|
| 1 | Exact copies | Same pixels or same SHA-1: keep one, the one with the right date |
| 2 | Google "-edited" copies | Keep the original, trash the edited copy, unless the edit is a real retouch |
| 3 | Junk | Screenshots of any file type (not only PNG), blurry, black, accidental, memes, receipts already done with |
| 4 | Look-alikes | Same scene within 5 minutes, or a copy exactly 1-7 hours off (clock shift): keep the single best, plus truly different moments or people |
| 5 | Action bursts | Keep the peak, the second best and one calm frame; make a short MP4 clip of the burst |
| 6 | Long videos | Over 1 minute: cut to a 25-35 s highlight clip, same-day events combined; trash the original only after the clip is uploaded and checked |

Why these rules: the first look-alike run used a 10-second window and missed thousands, and about
500 copies had clocks off by whole hours, so the 5-minute window and shift rule are both needed.
Photos in an action burst are held out of the look-alike pass, because that pass would throw away
the peak. Double videos (same clip saved twice) have no script yet: pair them by length, then
compare a frame and the sound before trashing one.

**Judging.** Contact sheets (30 numbered tiles) go to two judges; a photo is trashed only when both
say junk, and disagreements go to the owner on a page. Subagents of the AI running the job are the fast
judges (about 40 sheets each in a couple of minutes); asking the other AI is much slower. Paper
documents, IDs and anything private go only to subagents of the AI already running the job, never
to a third model or service, because each one they reach is another place they leave the house.

**Immich's trash empties itself** after the number of days set under Administration, Trash (30 by
default; at once when trash is turned off). Check that setting before the first pass, and keep each
pass's results short of that deadline, because otherwise photos are erased with no yes at all. If
trash is off, or the review could run past the deadline, stop and tell the owner before the first pass.

**Emptying the trash is permanent** and needs the owner's explicit yes each time, to the exact list
`empty.py` wrote; the script refuses if the trash changed since. Photos that were in Immich before
the move (uploaded straight from a phone) have no copy in the Takeout backup, so check they have
another copy before they are erased. Before emptying,
save the list of every file that will be erased (asset id, name, path, size) on the server. After,
check the files are really gone from disk (Immich erases them in a background job), and check for
hidden live-photo clips left without their photo.

## Gmail, when Google storage is also full

Optional, only if asked. Unsubscribe before deleting, trash rather than delete, keep anything from
real people, money, health, travel and anything the person wrote, and say plainly when no copy of
the mail exists. Emptying Gmail's trash is permanent and waits for the owner's explicit yes.

## Working on the server

- SQL and scripts go to the server as files (scp) and run there, because quotes inside an ssh
  command broke the SQL silently and returned nothing.
- The import folder may be read-only inside the container; remove it from the host side, only after
  the verify script shows 0 missing and the backup-share copy of the zips is checked.
- Keep notes in a memory file as you go (counts, sizes, log paths), because the job spans days and
  several chats.

## Done

Use these checks only for the phases the owner requested, so verification does not expand the job.

- Every file in the export is in Immich, shown by the verify script (0 missing).
- Google Photos shows 0 GB used and the phone still has its photos.
- Each clean-up pass has run on the whole library. If the owner said yes to emptying the trash, it
  was emptied and a list of every erased file is saved on the server.
- The person's phone backs up to Immich: a new photo taken on it shows up in Immich.
- Leftovers handled: work folders removed, deletion lists kept, one zip copy kept on the backup
  share, the API key revoked and its file removed (or a note saying the owner wants it kept).
