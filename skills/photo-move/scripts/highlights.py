#!/usr/bin/env python3
"""highlights.py - cut long home videos into ~30 s highlight clips, same-day videos combined into one.

  highlights.py list   --work DIR [--min-seconds 60] [--skip-album Highlights]
      Read-only. The owner's timeline videos longer than --min-seconds, oldest first, skipping clips
      made by these scripts and videos in the --skip-album album -> DIR/long.json, numbered from 1.
  highlights.py strips --work DIR
      6 frames across each video -> DIR/st/v001.jpg, for a first keep / trash / clip sort (server image).
  highlights.py rules
      Prints the first-sort instructions (answer lines "v001 KEEP|TRASH|CLIP <what it shows>").
  highlights.py triage --work DIR --answers ADIR
      Reads those answers -> DIR/triage.json and prints the numbers per verdict. Unanswered = KEEP.
      The owner then decides; the model's sort is only a suggestion.
  highlights.py plan   --work DIR --clip 1,2,5-9 [--trash 10,11] [--trash-out rows.json]
      The owner's picks. Clip videos filmed the same day within 3 h of the previous one become one event
      -> DIR/plan.json. --trash numbers become trash rows for trash.py.
  highlights.py sheets --work DIR
      24 evenly spaced frames per clip video with the second shown on each -> DIR/sh/s001.jpg (server image).
  highlights.py prompt --work DIR --event N
      Prints the segment-picking prompt for event N and the sheet files to attach, in order.
  highlights.py segs   --work DIR --answers ADIR
      Reads "v003 12.0-20.5, 41.0-50.0" / "v004 none" lines and keeps an event only if every video is
      answered, each segment lies inside its video and lasts >= 3 s, and the total is 24-36 s (one
      video) or 28-42 s (several) -> DIR/segs.json. Prints events that need asking again.
  highlights.py render --work DIR
      ffprobe for orientation and sound, then ffmpeg (server image): each segment scaled and padded to
      1920x1080 or 1080x1920 (the event's majority), 30 fps, 0.35 s fades, AAC stereo 48 kHz, joined
      -> DIR/hl/h000.mp4. Finished clips are not redone.
  highlights.py upload --work DIR --album ALBUM_ID
      Uploads each clip as Highlight_YYYYMMDD_HHMMSS.mp4 dated and placed like the event's first video,
      adds it to the album, reads it back. Log: DIR/clips.json.
  highlights.py rows   --work DIR --out rows.json
      Trash rows for the original videos of every event whose clip was verified. Originals go only
      after their clip is in Immich. Feed rows.json to: trash.py move --log longvid.log
Needs IMMICH_KEY_FILE, IMMICH_USER, IMMICH_LIBRARY (see common.py).
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

RULES = """Do not run commands. Each attached strip shows 6 evenly spaced frames of one home video from a family library (images attached in the order listed). For each, one line:
vNNN KEEP|TRASH|CLIP <what it shows, under 12 words>
TRASH = no lasting value (pocket/floor/blurry/accidental, blank screen, TV or screen recording of nothing personal, duplicate-looking test). CLIP = long and mostly slow but has a moment worth a 30-second highlight. KEEP = people/events worth keeping whole (speeches, performances, recitals, games with family, babies, holidays). When unsure, KEEP.
(Then one line per video: "vNNN: <date>, <m> min <s> s, <MB> MB, file <name>".)"""
TRIAGE = re.compile(r"^v(\d{3}) (KEEP|TRASH|CLIP) (.+)$", re.M)
SEG = re.compile(r"^v(\d{3}) (none|(?:[\d.]+-[\d.]+[,\s]*)+)\s*$", re.M)


def W(a, n):
    return os.path.join(a.work, n)


def nums(s):
    out = []
    for part in filter(None, (s or "").split(",")):
        x, _, y = part.partition("-")
        out += list(range(int(x), int(y or x) + 1))
    return out


def long_list(a):
    return json.load(open(W(a, "long.json")))


def cmd_list(a):
    os.makedirs(a.work, exist_ok=True)
    rows = C.q(f"""select a.id,a."originalFileName",to_char(a."localDateTime" at time zone 'UTC','YYYY-MM-DD HH24:MI'),
  coalesce(e."fileSizeInByte",0),coalesce(a.duration::text,'0'),a."originalPath",coalesce(e.city,''),a."isFavorite",
  coalesce((select string_agg(al."albumName",', ') from album_asset x join album al on al.id=x."albumId" where x."assetId"=a.id),'')
  from asset a join asset_exif e on e."assetId"=a.id where {C.mine()} and a.status='active' and a.type='VIDEO'
  and a.visibility='timeline' and a."originalFileName" not like 'Action\\_%' and a."originalFileName" not like 'Highlight\\_%'
  order by a."localDateTime";""")
    L = []
    for r in rows:
        d = C.ms(r[4])
        if d > a.min_seconds * 1000 and a.skip_album not in r[8].split(", "):
            L.append({"n": len(L) + 1, "id": r[0], "name": r[1], "when": r[2], "bytes": int(r[3]), "ms": d, "path": r[5],
                      "city": r[6], "fav": r[7] == "t", "albums": r[8]})
    json.dump(L, open(W(a, "long.json"), "w"))
    print("videos over", a.min_seconds, "s:", len(L), "GB", round(sum(x["bytes"] for x in L) / 1e9, 2),
          "favorites", sum(x["fav"] for x in L), "in albums", sum(bool(x["albums"]) for x in L))


def run_sh(a, lines):
    """Write a shell script into the work folder and run it in the server image (ffmpeg there)."""
    open(W(a, "job.sh"), "w").write("set -e\n" + "\n".join(lines) + "\n")
    C.run_in_server(["/o/job.sh"], a.work)


def cmd_strips(a):
    os.makedirs(W(a, "st"), exist_ok=True); lines = []
    for v in long_list(a):
        f = f"/o/st/v{v['n']:03d}.jpg"; s = v["ms"] / 1000; p = shlex.quote(v["path"])
        lines.append(f"if [ ! -s {f} ]; then")
        for i, frac in enumerate((0.04, 0.2, 0.36, 0.52, 0.68, 0.84)):
            lines.append(f"ffmpeg -nostdin -v error -y -ss {s * frac:.2f} -i {p} -frames:v 1 -vf "
                         f"\"scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2\" /tmp/f{i}.jpg "
                         f"|| ffmpeg -nostdin -v error -y -f lavfi -i color=black:s=320x180 -frames:v 1 /tmp/f{i}.jpg")
        lines.append(f"ffmpeg -nostdin -v error -y " + " ".join(f"-i /tmp/f{i}.jpg" for i in range(6)) +
                     f" -filter_complex hstack=inputs=6 -q:v 4 {f} || echo FAIL {v['n']}")
        lines.append("fi")
    run_sh(a, lines)
    print("strips", len(glob.glob(W(a, "st/v*.jpg"))))


def cmd_triage(a):
    L = long_list(a); V = {}
    for f in sorted(glob.glob(os.path.join(a.answers, "*.txt"))):
        for n, s, d in TRIAGE.findall(open(f).read()):
            V.setdefault(int(n), (s, d.strip()))
    miss = [v["n"] for v in L if v["n"] not in V]
    for n in miss:
        V[n] = ("KEEP", "(no answer)")
    json.dump({str(k): [L[k - 1]["id"], *v] for k, v in V.items()}, open(W(a, "triage.json"), "w"))
    for s in ("KEEP", "CLIP", "TRASH"):
        print(s, ",".join(str(k) for k in sorted(V) if V[k][0] == s))
    print("unanswered (counted as KEEP)", miss)


def cmd_plan(a):
    L = long_list(a); clip = sorted(set(nums(a.clip))); trash = sorted(set(nums(a.trash)))
    if set(clip) & set(trash) or max(clip + trash, default=0) > len(L):
        sys.exit("a number is in both lists or out of range")
    t = lambda n: dt.datetime.strptime(L[n - 1]["when"], "%Y-%m-%d %H:%M")
    ev = []
    for n in clip:
        if ev and t(n).date() == t(ev[-1][-1]).date() and (t(n) - t(ev[-1][-1])).total_seconds() <= 3 * 3600:
            ev[-1].append(n)
        else:
            ev.append([n])
    json.dump({"clip": clip, "events": ev, "trash": trash}, open(W(a, "plan.json"), "w"))
    if a.trash_out:
        json.dump([["longvid", n, 0, L[n - 1]["id"], "owner-trash"] for n in trash], open(a.trash_out, "w"))
    print("clip videos", len(clip), "events", len(ev), "multi-video events", sum(len(e) > 1 for e in ev),
          "| trash", len(trash), "GB", round(sum(L[n - 1]["bytes"] for n in trash) / 1e9, 2))


def cmd_sheets(a):
    L = long_list(a); P = json.load(open(W(a, "plan.json"))); os.makedirs(W(a, "sh"), exist_ok=True); lines = []
    for n in P["clip"]:
        v = L[n - 1]; f = f"/o/sh/s{n:03d}.jpg"; s = v["ms"] / 1000; p = shlex.quote(v["path"])
        lines.append(f"if [ ! -s {f} ]; then")
        for i in range(24):
            ts = s * (i + 0.5) / 24
            base = "scale=300:300:force_original_aspect_ratio=decrease,pad=300:320:(ow-iw)/2:20"
            lines.append(f"ffmpeg -nostdin -v error -y -ss {ts:.1f} -i {p} -frames:v 1 -vf \"{base},drawtext=text='{ts:.1f}s':x=4:y=2:"
                         f"fontsize=16:fontcolor=yellow\" /tmp/g{i:02d}.jpg 2>/dev/null || ffmpeg -nostdin -v error -y -ss {ts:.1f} "
                         f"-i {p} -frames:v 1 -vf \"{base}\" /tmp/g{i:02d}.jpg")
        lines.append(f"ffmpeg -nostdin -v error -y -i /tmp/g%02d.jpg -vf tile=6x4 -frames:v 1 -q:v 4 {f}")
        lines.append("fi")
    run_sh(a, lines)
    print("sheets", len(glob.glob(W(a, "sh/s*.jpg"))))


def cmd_prompt(a):
    L = long_list(a); e = json.load(open(W(a, "plan.json")))["events"][a.event]
    tgt = ("about 30 seconds total (25-35 s)" if len(e) == 1 else "about 35 seconds total across ALL these videos combined "
           "(30-40 s); they were filmed the same day, likely one event, and will play back to back as one movie")
    print("Attach in order:", " ".join(os.path.abspath(W(a, f"sh/s{n:03d}.jpg")) for n in e))
    print("Do not run commands. Each attached sheet is 24 evenly spaced frames (seconds shown top-left) of a family home video, "
          "in this order: " + ", ".join(f"v{n:03d} ({L[n - 1]['ms'] / 1000:.0f} s, filmed {L[n - 1]['when']})" for n in e) +
          f""".
Make a highlight of {tgt}. Choose segments, each at least 4 s, in time order, covering the best moments (the play, the goal, the swing, singing faces, the reaction, kids in the snow) and skipping setup, empty frames, walking and repeats. A video may get "none" if it adds nothing. Output only one line per video:
v003 12.0-20.5, 41.0-50.0
v004 none""")


def cmd_segs(a):
    L = long_list(a); E = json.load(open(W(a, "plan.json")))["events"]; o = {}
    for f in sorted(glob.glob(os.path.join(a.answers, "*.txt"))):
        for n, s in SEG.findall(open(f).read()):
            o[int(n)] = [tuple(map(float, x.split("-"))) for x in re.findall(r"[\d.]+-[\d.]+", s)]
    good, redo = {}, []
    for i, e in enumerate(E):
        dur = {n: L[n - 1]["ms"] / 1000 for n in e}
        ok = all(n in o for n in e) and not any(not (0 <= x < y <= dur[n] + .5) or y - x < 3 for n in e for x, y in o.get(n, []))
        tot = sum(y - x for n in e for x, y in o.get(n, []))
        if ok and (24 if len(e) == 1 else 28) <= tot <= (36 if len(e) == 1 else 42):
            good[str(i)] = [[n, x, y] for n in e for x, y in o[n]]
        else:
            redo.append(i)
    json.dump(good, open(W(a, "segs.json"), "w"))
    print("events ready", len(good), "of", len(E), "| ask again:", redo)


def cmd_render(a):
    L = long_list(a); P = json.load(open(W(a, "plan.json"))); S = json.load(open(W(a, "segs.json")))
    os.makedirs(W(a, "hl/tmp"), exist_ok=True)
    need = sorted({n for i in S for n, _, _ in S[i]})
    probe = C.run_in_server(["-c", "\n".join(
        f"echo \"{n}|$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height:stream_side_data=rotation "
        f"-of csv=p=0:nk=1 {shlex.quote(L[n - 1]['path'])} | tr '\\n' ' ')|$(ffprobe -v error -select_streams a "
        f"-show_entries stream=index -of csv=p=0 {shlex.quote(L[n - 1]['path'])} | head -1)\"" for n in need)],
        a.work, capture=True)
    portrait, sound = {}, {}
    for l in probe.splitlines():
        n, v, au = l.split("|"); x = v.replace(",", " ").split()
        w, h = int(x[0]), int(x[1]); rot = any(t.lstrip("-") in ("90", "270") for t in x[2:])
        portrait[int(n)] = (h > w) != rot; sound[int(n)] = au.strip() != ""
    out = []
    for i, segs in S.items():
        i = int(i); e = P["events"][i]
        silent = [n for n in e if not sound.get(n)]
        if silent:
            print(f"event {i}: video(s) {silent} have no sound track; not rendered (the proven recipe needs audio)"); continue
        Wd, Ht = (1080, 1920) if sum(portrait[n] for n in e) * 2 > len(e) else (1920, 1080)
        f = f"/o/hl/h{i:03d}.mp4"; parts = []
        out.append(f"if [ ! -s {f} ]; then")
        for k, (n, x, y) in enumerate(segs):
            d = round(y - x, 2); t = f"/o/hl/tmp/e{i:03d}_{k}.mp4"; parts.append(t)
            vf = (f"scale={Wd}:{Ht}:force_original_aspect_ratio=decrease,pad={Wd}:{Ht}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,"
                  f"format=yuv420p,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0, d - 0.35)}:d=0.35")
            af = f"aresample=48000,aformat=channel_layouts=stereo,afade=t=in:st=0:d=0.35,afade=t=out:st={max(0, d - 0.35)}:d=0.35"
            out.append(f"ffmpeg -nostdin -v error -y -ss {x} -t {d} -i {shlex.quote(L[n - 1]['path'])} -vf \"{vf}\" -af \"{af}\" "
                       f"-c:v libx264 -preset medium -crf 21 -c:a aac -b:a 160k -ar 48000 {t}")
        lst = f"/o/hl/tmp/e{i:03d}.txt"
        out.append("printf '%s\\n' " + " ".join(f"\"file '{t}'\"" for t in parts) + f" > {lst}")
        out.append(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {lst} -c copy -movflags +faststart {f}.part.mp4 && mv {f}.part.mp4 {f}")
        out.append("fi")
    run_sh(a, out)
    print("highlight clips", len(glob.glob(W(a, "hl/h*.mp4"))))


def cmd_upload(a):
    L = long_list(a); P = json.load(open(W(a, "plan.json")))
    log = W(a, "clips.json"); done = json.load(open(log)) if os.path.exists(log) else {}
    C.owner(); C.ids_sql([a.album])
    new = {}
    for i, e in enumerate(P["events"]):
        src = f"h{i:03d}.mp4"
        if str(i) in done or not os.path.exists(W(a, "hl/" + src)):
            continue
        ids = [L[n - 1]["id"] for n in e]
        first = min(L[n - 1]["when"] for n in e)
        name = "Highlight_" + dt.datetime.strptime(first, "%Y-%m-%d %H:%M").strftime("%Y%m%d_%H%M") + f"_{i:03d}.mp4"
        done[str(i)] = new[str(i)] = C.clip_upload(W(a, "hl"), src, name, ids, "photo-move-highlights")
        json.dump(done, open(log, "w"))
    print("uploaded now", len(new), "total", len(done), flush=True)
    if new:
        print("verified", C.clip_finish(new, album=a.album), "of", len(new))
        json.dump(done, open(log, "w"))


def cmd_rows(a):
    L = long_list(a); P = json.load(open(W(a, "plan.json"))); d = json.load(open(W(a, "clips.json")))
    rows = [["longvid", n, int(k), L[n - 1]["id"], "highlight-made"] for k, v in d.items() if v.get("ok") for n in P["events"][int(k)]]
    json.dump(rows, open(a.out, "w"))
    print("events verified", sum(1 for v in d.values() if v.get("ok")), "of", len(P["events"]), "| originals to trash", len(rows), "->", a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for n in ("list", "strips", "triage", "plan", "sheets", "prompt", "segs", "render", "upload", "rows"):
        p = sp.add_parser(n); p.add_argument("--work", required=True)
        if n == "list": p.add_argument("--min-seconds", type=int, default=60); p.add_argument("--skip-album", default="Highlights")
        if n in ("triage", "segs"): p.add_argument("--answers", required=True)
        if n == "plan":
            p.add_argument("--clip", required=True); p.add_argument("--trash", default=""); p.add_argument("--trash-out")
        if n == "prompt": p.add_argument("--event", type=int, required=True)
        if n == "upload": p.add_argument("--album", required=True)
        if n == "rows": p.add_argument("--out", required=True)
    sp.add_parser("rules")
    a = ap.parse_args()
    if a.cmd == "rules":
        return print(RULES)
    {"list": cmd_list, "strips": cmd_strips, "triage": cmd_triage, "plan": cmd_plan, "sheets": cmd_sheets, "prompt": cmd_prompt,
     "segs": cmd_segs, "render": cmd_render, "upload": cmd_upload, "rows": cmd_rows}[a.cmd](a)


if __name__ == "__main__":
    main()
