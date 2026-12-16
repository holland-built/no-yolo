# photo-move scripts

Run these on the machine that runs Immich's Docker containers. Set these first (details in `common.py`):

```bash
export IMMICH_KEY_FILE=/root/owner-immich-key   # file holding the library owner's API key
export IMMICH_USER='Owner Name'                 # that owner's Immich user name; scripts refuse a key from anyone else
export IMMICH_LIBRARY=/srv/immich/library       # host folder Immich mounts as /data
# optional: IMMICH_URL, IMMICH_PG, IMMICH_SERVER, IMMICH_ML (container names)
```

Every script prints its full help with `-h`. Nothing deletes without `--go` (or `--yes` for `empty.py`), and every change is logged first. Trash rows from every step go through `trash.py`, except `dupes.py apply`, which moves the removed copy's albums to the kept copy first and then trashes it with its own owner, favorite and checksum checks; run it only after every row in `review.tsv` is settled.

| Script | Purpose | Example |
|---|---|---|
| `common.py` | Shared helpers (API, database, upload, Docker runs). Not run directly. | |
| `import.sh` | Load all Takeout zip parts into Immich with immich-go, refusing a wrong part count. | `./import.sh --immich-go /opt/immich-go/immich-go --zips '/photos/takeout/takeout-*.zip' --expect 26 --tz America/New_York --log /root/import --dry-run` |
| `verify.py` | SHA-1 every zip file against Immich, upload what is missing, re-hash stored files. | `./verify.py zips --zips '/photos/takeout/takeout-*.zip' --expect 26 --out missing.tsv` then `./verify.py fill ... --missing missing.tsv --log fill.log --go`, `./verify.py disk --log disk.out` |
| `dupes.py` | Identical copies and Google "-edited" copies: pixel compare, keep the best, fix UTC dates. | `./dupes.py scan --work w/dupes; ./dupes.py compare --work w/dupes; ./dupes.py plan --work w/dupes --tz America/New_York; ./dupes.py apply --work w/dupes --log same.log --go` |
| `near.py` | Group look-alike shots by embedding and time (including clock-shifted copies), parse best-shot picks. | `./near.py pairs --work w/near; ./near.py group --work w/near --hold w/act/hold.json; ./near.py sheets --work w/near` then `./near.py verdicts --work w/near --answers w/near/answers --out near-rows.json` |
| `sheets.py` | Draw contact sheets for judging: numbered 30-tile sheets, or colour-framed group sheets. | `./sheets.py groups --work w/near` or `./sheets.py numbered --work w/junk/s1` |
| `junk.py` | Find screenshots, saves, receipts, blurry/black shots and sub-2 s videos; two-judge verdicts. | `./junk.py export --work w/junk; ./junk.py classify --work w/junk; ./junk.py plan --work w/junk --sheets w/junk/s1` then `./junk.py verdicts --sheets w/junk/s1 --j1 a1 --j2 a2 --out junk-rows.json --disputed disputed.json` |
| `action.py` | Turn fast bursts into the best stills plus a short MP4 clip; protect burst photos from other steps. | `./action.py runs --work w/act; ./action.py sheets --work w/act; ./action.py peaks --work w/act --answers w/act/ja` ... `./action.py rows --work w/act --out action-rows.json` |
| `highlights.py` | Cut long videos into 25-35 s highlight clips (same-day videos combined), then trash originals. | `./highlights.py list --work w/vid; ./highlights.py plan --work w/vid --clip 1-9,12 --trash 10,11 --trash-out vid-trash.json` ... `./highlights.py upload --work w/vid --album <album id>` |
| `trash.py` | Move rows to Immich trash (skips favorites, album items, other owners, held ids), log first; restore from the log. | `./trash.py move --log near.log --hold w/act/hold.json --go < near-rows.json`; `./trash.py restore --log near.log --go < ids.json` |
| `empty.py` | Write the list of everything in the owner's trash, then empty it, only with the owner's yes. | `./empty.py --list emptied-20261202.txt`, show it to the owner, then after their yes `./empty.py --list emptied-20261202b.txt --approved emptied-20261202.txt --yes` |

Steps that need OpenCV (`dupes.py compare`, `sheets.py`, `junk.py export`, `action.py sheets|peaksheets|clips`) start a throwaway copy of the Immich ML image with no network, the library mounted read-only at `/data`, and the work folder at `/w`. Video steps use the ffmpeg inside the Immich server image the same way. Nothing new is installed.

Model judging (sending sheets to a vision model) is left to the skill: each judging script has a `rules` command that prints the exact instructions, and a `verdicts`/`peaks`/`plan`/`segs` command that checks the answer format and refuses incomplete answers.
