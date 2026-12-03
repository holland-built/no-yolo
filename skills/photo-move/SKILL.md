---
name: photo-move
description: "Use when someone's Google Photos (or Google storage) is full and their pictures should move to a self-hosted Immich server, or when an Immich library needs cleaning: duplicates, look-alike shots, screenshots and junk, bursts, long videos. Triggers: move photos off Google, Google storage full, Takeout to Immich, clean up photos, too many duplicates, same photos, delete screenshots, best shot, highlight clips, empty the Immich trash."
---

The owner of this job is not a programmer and is doing it for a family member, whose photos
cannot be replaced. Every rule below exists so that nothing is lost, and so that the clean-up runs
by itself instead of the owner picking photos by hand for months. Scripts are in
[scripts/README.md](scripts/README.md); read it before starting.

## Before anything else

Collect, in one "Waiting on you" block: whose account it is, the Immich server and that person's
Immich user, where the backup copy of the export goes, and whether the person's phone still backs
up to Google. The API key for the person's Immich user is made by the owner in Immich and saved to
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
- Import with immich-go under the person's user (no time limit; the full run took hours). Its
  report is not proof: "server asset upgraded" replaced same-named files and dropped distinct
  photos. Proof is the verify script, which matches the SHA-1 of every photo and video in the zips
  to Immich, then uploads whatever is missing.
- Times: immich-go's sidecar times were read as UTC, so many photos landed 4-5 hours late. Fix
  dates when a copy is found shifted, and expect clock-shifted copies in the duplicate passes.
- Photos that exist elsewhere (iCloud, email attachments, albums friends shared) are not in the
  Google export. Ask, and add them the same way.

## Deleting from Google

Deleting in Google Photos also deletes on a phone that syncs to it, so in this order:

1. Phone: Google Photos backup off (or the app removed), Locked Folder checked.
2. The owner and the person say OK to the list.
3. Trash 10 recent photos in Google as a test; the person checks the phone still has them.
4. Trash the rest (scripted batches in the owner's browser, stopping on any "permanently" prompt).
   Storage drops at once; Google empties its trash by itself after 30 days, so leave it.

## Cleaning the library

The owner wants this automatic: no picking photos one by one. Run every pass across the whole
library, put the results in front of the owner as pages they can answer in letters and numbers,
then act on the answer. Each pass moves photos to the Immich trash only, through the trash script,
which skips favorites, photos in albums and other people's photos, and logs every id first so it
can be undone.

Passes that worked, in this order:

| Pass | Rule |
|---|---|
| Exact copies | Same pixels or same SHA-1: keep one, the one with the right date |
| Google "-edited" copies | Keep the original, trash the edited copy, unless the edit is a real retouch |
| Junk | Screenshots of any file type (not only PNG), blurry, black, accidental, memes, receipts already done with |
| Look-alikes | Same scene within 5 minutes, or a copy exactly 1-7 hours off (clock shift): keep the single best, plus truly different moments or people |
| Action bursts | Keep the peak, the second best and one calm frame; make a short MP4 clip of the burst |
| Long videos | Over 1 minute: cut to a 25-35 s highlight clip, same-day events combined; trash the original only after the clip is uploaded and checked |

Why these rules: the first look-alike run used a 10-second window and missed thousands, and about
500 copies had clocks off by whole hours, so the 5-minute window and shift rule are both needed.
Photos in an action burst are held out of the look-alike pass, because that pass would throw away
the peak. Double videos (same clip saved twice) have no script yet: pair them by length, then
compare a frame and the sound before trashing one.

**Judging.** Contact sheets (30 numbered tiles) go to two judges; a photo is trashed only when both
say junk, and disagreements go to the owner on a page. Claude subagents are the fast judges (about
40 sheets each in a couple of minutes); an outside model is much slower. Paper documents, IDs and
anything private never go to a model outside Anthropic, because they leave the house.

**Emptying the trash is permanent** and needs the owner's explicit yes each time. Before emptying,
save the list of every file that will be erased (asset id, name, path, size) on the server. After,
check the files are really gone from disk (Immich erases them in a background job), and check for
hidden live-photo clips left without their photo.

## Gmail, when Google storage is also full

Optional, only if asked. Unsubscribe before deleting, trash rather than delete, keep anything from
real people, money, health, travel and anything the person wrote, and say plainly when no copy of
the mail exists before emptying Gmail's trash.

## Working on the server

- SQL and scripts go to the server as files (scp) and run there, because quotes inside an ssh
  command broke the SQL silently and returned nothing.
- The import folder may be read-only inside the container; delete it from the host side.
- Keep notes in a memory file as you go (counts, sizes, log paths), because the job spans days and
  several chats.

## Done

- Every file in the export is in Immich, shown by the verify script (0 missing).
- Google Photos shows 0 GB used and the phone still has its photos.
- Each clean-up pass has run on the whole library, trash emptied on the owner's yes, and a list of
  every erased file is saved on the server.
- The person's phone backs up to Immich.
- Leftovers handled: work folders removed, deletion lists kept, one zip copy kept on the backup
  share, the API key revoked and its file removed (or a note saying the owner wants it kept).
