#!/usr/bin/env python3
"""action.py - turn fast bursts (a jump, a splash, blowing out candles) into the best still or two
plus a short MP4 clip of the whole burst, then trash the other frames.

  action.py runs  --work DIR    Read-only. Camera photos (not GIF/PNG) on the timeline taken
                                 <= 1.2 s after the previous one, in runs of 5 or more -> DIR/runs.json
                                 {"r001": [[id, local time, file name, bytes, preview path, favorite, albums], ...]}
                                 and DIR/hold.json (every photo in a run; give it to near.py group
                                 --hold and trash.py move --hold so look-alike steps never touch them).
  action.py sheets --work DIR    One sheet per run (up to 30 frames sampled, 5 per row, "r001 12"
                                 labels) -> DIR/out/r001.jpg. Runs in the ML image.
  action.py rules [--second]     Prints the model instructions for the first look (what kind of run,
                                 where the peak is) or the close second look at the peak.
  action.py peaks --work DIR --answers ADIR
                                 Reads "r001 TYPE=ACTION PEAK=12 ALT=13 CLIP=yes CONF=high WHAT=..." lines
                                 -> DIR/verdict.json, DIR/peaks.json (peak +-4 frames, first, last, ALT)
                                 and DIR/context.txt (one "r001: WHAT (guess 12)" line per run; add the
                                 lines for a batch under the --second rules).
  action.py peaksheets --work DIR
                                 Close-up sheets of those frames, 4 per row -> DIR/pk/r001.jpg (ML image).
  action.py plan --work DIR --answers ADIR2
                                 Reads "r001 ACTION=yes PEAK=12 ALT=14 CALM=3 CONF=high" lines -> DIR/act.json
                                 (frames for the clip, with Google re-saves of the same frame dropped;
                                 playback speed 4-12 fps from the burst's real pace; stills to keep =
                                 peak, second best, one calm) and DIR/short.json: runs of <= 6 s with
                                 CLIP=yes and >= 5 frames, the ones that became clips in the real run.
  action.py clips --work DIR     Writes the frames (ML image) and encodes DIR/clips/r001.mp4 with ffmpeg
                                 (server image), holding the last frame 0.8 s.
  action.py upload --work DIR [--only r001 ...]
                                 Uploads each clip as Action_YYYYMMDD_HHMMSS_r001.mp4, dated and placed
                                 like the burst's first photo, then reads each one back. Log: DIR/clips.json.
  action.py rows --work DIR --out rows.json [--keep-all r005,r017]
                                 For each verified clip whose frame count is right, trash rows for every
                                 frame except the kept stills. --keep-all = runs the owner wants whole.
                                 Feed rows.json to: trash.py move --log action.log
Needs IMMICH_KEY_FILE, IMMICH_USER, IMMICH_LIBRARY (see common.py).
"""
import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

RULES1 = """Each sheet is one fast run of a family's photos, in time order, left to right then down, labelled "rNNN frame". (Runs over 30 frames are sampled, so frame numbers can skip. Edited re-saves of the same frame may sit next to each other.) Decide what each run is:
ACTION = a subject or object changes state in a way that has a best split second (jump, dive, throw, catch, goal, swing, splash, flip, dance move, blowing candles, opening a gift with a reaction, pet leap, fireworks, toss, wave wipeout, hug or kiss moment, confetti). Blinks, small pose shifts, camera shake, walking camera, or moving surf behind a still pose are NOT action.
POSED = people standing or posing with small differences.
SCENE = places, objects, food, performances seen from afar with nothing peaking.
For ACTION name the PEAK: compare neighbours; jump = most people with both feet clear of the ground and highest, plus visible good faces; throw/kick/hit = contact or release; dive/splash = body in mid-air or biggest splash; candles = cheeks full or flame going out; reaction = biggest expression. Give a second best ALT. If you cannot see a clear peak use PEAK=? . CLIP=yes when playing the frames in order would be fun and continuous, else no.
Output ONLY one line per sheet:
r001 TYPE=ACTION PEAK=12 ALT=13 CLIP=yes CONF=high WHAT=family jumping on beach
r002 TYPE=POSED PEAK=- ALT=- CLIP=no CONF=high WHAT=group photo"""
RULES2 = """Each sheet shows, in time order, close neighbours of a suspected best moment from one action run (plus its first and last frame), labelled "rNNN frame". Earlier description and guess are listed below. Look closely, ignore the guess if wrong. Choose:
PEAK = the best split second (jump: most people with both feet off the ground and highest, with visible good faces; throw/kick/hit: contact or release; dive/splash: body in mid-air or biggest splash; reaction: biggest expression), sharp enough to enjoy.
ALT = second best showing a visibly different instant.
CALM = one good before/after still worth keeping, or - if none adds anything.
ACTION=no if this is really just posing or nothing peaks.
Output ONLY one line per sheet:
r001 ACTION=yes PEAK=12 ALT=14 CALM=3 CONF=high"""
P1 = re.compile(r"^(r\d{3}) TYPE=(ACTION|POSED|SCENE) PEAK=([\d?\-]+) ALT=([\d?\-]+) CLIP=(yes|no) CONF=(high|low|medium) WHAT=(.*)$", re.M)
P2 = re.compile(r"^(r\d{3}) ACTION=(yes|no) PEAK=(\d+|-) ALT=(\d+|-) CALM=(\d+|-) CONF=(\w+)\s*$", re.M)


def W(a, n):
    return os.path.join(a.work, n)


def cmd_runs(a):
    os.makedirs(a.work, exist_ok=True)
    rows = C.q(f"""create temp table k as select a.id,a."originalFileName" f,a."localDateTime" t,e."fileSizeInByte" z,
  (select path from asset_file x where x."assetId"=a.id and x.type='preview' and not x."isEdited" limit 1) p,a."isFavorite" fav,
  (select count(*) from album_asset y where y."assetId"=a.id) al
  from asset a join asset_exif e on e."assetId"=a.id where {C.mine()} and a.status='active' and a.type='IMAGE'
  and a.visibility='timeline' and a."originalFileName" !~* '\\.(gif|png)$' and e.make is not null;
with o as(select *,lag(t) over(order by t,f) pv from k),
 g as(select *,sum(case when pv is null or t-pv>interval '1.2 seconds' then 1 else 0 end) over(order by t,f,id) n from o)
select n,id,t,f,z,p,fav,al from g where n in(select n from g group by n having count(*)>=5) order by t,f,id;""")
    R = collections.OrderedDict()
    for r in rows:
        R.setdefault(r[0], []).append(r[1:])
    runs = {f"r{n:03d}": v for n, v in enumerate(R.values(), 1)}
    json.dump(runs, open(W(a, "runs.json"), "w"))
    json.dump(sorted({r[0] for v in runs.values() for r in v}), open(W(a, "hold.json"), "w"))
    print("runs", len(runs), "photos", sum(map(len, runs.values())), "GB", round(sum(int(r[3] or 0) for v in runs.values() for r in v) / 1e9, 2))


def _sheets():
    import cv2
    import numpy as np
    D = json.load(open("/w/runs.json")); os.makedirs("/w/out", exist_ok=True)
    for k, v in D.items():
        keep = v
        if len(v) > 30:
            keep = [v[i] for i in np.linspace(0, len(v) - 1, 30).round().astype(int)]
        Wd, Ht = 300, 262; ts = []
        for r in keep:
            im = cv2.imread(r[4]) if r[4] else None; o = np.full((Ht, Wd, 3), 40, np.uint8)
            cv2.putText(o, f"{k} {v.index(r) + 1}", (4, 20), cv2.FONT_HERSHEY_SIMPLEX, .62, (0, 255, 255), 2)
            if im is not None:
                s = min((Wd - 4) / im.shape[1], (Ht - 28) / im.shape[0])
                q = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
                o[26:26 + q.shape[0], 2:2 + q.shape[1]] = q
            ts.append(o)
        while len(ts) % 5:
            ts.append(np.zeros((Ht, Wd, 3), np.uint8))
        cv2.imwrite(f"/w/out/{k}.jpg", np.vstack([np.hstack(ts[x:x + 5]) for x in range(0, len(ts), 5)]), [1, 83])


def cmd_peaks(a):
    D = json.load(open(W(a, "runs.json"))); o = {}
    for f in glob.glob(os.path.join(a.answers, "*.txt")):
        for m in P1.findall(open(f).read()):
            if m[0] in D and (not m[2].isdigit() or 1 <= int(m[2]) <= len(D[m[0]])):
                o.setdefault(m[0], list(m[1:]))
    P = {}
    for k, v in o.items():
        if v[0] == "ACTION" and v[1].isdigit():
            n = len(D[k]); p = int(v[1]) - 1; s = {0, n - 1} | {x for x in range(p - 4, p + 5) if 0 <= x < n}
            if v[2].isdigit() and int(v[2]) <= n:
                s.add(int(v[2]) - 1)
            P[k] = sorted(s)
    json.dump(o, open(W(a, "verdict.json"), "w")); json.dump(P, open(W(a, "peaks.json"), "w"))
    open(W(a, "context.txt"), "w").write("".join(f"{k}: {o[k][5]} (guess {o[k][1]})\n" for k in sorted(P)))
    print("answered", len(o), "of", len(D), "missing", [k for k in D if k not in o][:20], "| action with a peak", len(P))


def _peaksheets():
    import cv2
    import numpy as np
    D = json.load(open("/w/runs.json")); P = json.load(open("/w/peaks.json")); os.makedirs("/w/pk", exist_ok=True)
    for k in P:
        Wd, Ht = 400, 420; ts = []
        for j in P[k]:
            im = cv2.imread(D[k][j][4]) if D[k][j][4] else None; o = np.full((Ht, Wd, 3), 40, np.uint8)
            cv2.putText(o, f"{k} {j + 1}", (4, 22), cv2.FONT_HERSHEY_SIMPLEX, .75, (0, 255, 255), 2)
            if im is not None:
                s = min((Wd - 4) / im.shape[1], (Ht - 30) / im.shape[0]); q = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
                q = q[:Ht - 28, :Wd - 2]; o[28:28 + q.shape[0], 2:2 + q.shape[1]] = q
            ts.append(o)
        while len(ts) % 4:
            ts.append(np.zeros((Ht, Wd, 3), np.uint8))
        cv2.imwrite(f"/w/pk/{k}.jpg", np.vstack([np.hstack(ts[x:x + 4]) for x in range(0, len(ts), 4)]), [1, 86])


def cmd_plan(a):
    D = json.load(open(W(a, "runs.json"))); V = json.load(open(W(a, "verdict.json"))); P = json.load(open(W(a, "peaks.json")))
    O = {}
    for f in glob.glob(os.path.join(a.answers, "*.txt")):
        for m in P2.findall(open(f).read()):
            k = m[0]
            if k in P and all(x == "-" or int(x) - 1 in P[k] for x in m[2:5]) and (m[1] == "no" or m[2] != "-"):
                O.setdefault(k, m[1:])
    A = {}
    for k, v in O.items():
        if v[0] != "yes":
            continue
        rows = D[k]; fr = []; seen = {}
        for j, r in enumerate(rows):  # drop Google re-saves of the same frame, keep the bigger file
            key = re.sub(r"\(\d+\)|-edited", "", r[2]).lower().rsplit(".", 1)[0]
            if key in seen:
                i = seen[key]
                if int(r[3] or 0) > int(rows[i][3] or 0):
                    fr[fr.index(i)] = j; seen[key] = j
                continue
            seen[key] = j; fr.append(j)
        ts = lambda r: dt.datetime.fromisoformat(re.sub(r"\+00$", "+00:00", r[1]))
        span = (ts(rows[-1]) - ts(rows[0])).total_seconds()
        fps = round(min(12, max(4, (len(fr) - 1) / span if span > .5 else 10)), 2)
        keep = list(dict.fromkeys(int(x) - 1 for x in v[1:4] if x != "-"))
        A[k] = {"frames": fr, "fps": fps, "span": span, "peak": keep[0], "keep": keep, "clip": V[k][3] == "yes",
                "what": V[k][5], "conf": v[4]}
    S = sorted(k for k, x in A.items() if x["span"] <= 6 and x["clip"] and len(x["frames"]) >= 5)
    json.dump(A, open(W(a, "act.json"), "w")); json.dump(S, open(W(a, "short.json"), "w"))
    print("second look answered", len(O), "of", len(P), "| action", len(A), "| short clips", len(S),
          "frames to trash", sum(len(D[k]) - len(A[k]["keep"]) for k in S))


def _frames():
    import cv2
    import numpy as np
    D = json.load(open("/w/runs.json")); A = json.load(open("/w/act.json")); S = json.load(open("/w/short.json"))
    miss = 0
    for k in S:
        a = A[k]; ims = [cv2.imread(D[k][j][4]) for j in a["frames"]]; ims = [i for i in ims if i is not None]
        miss += len(a["frames"]) - len(ims)
        H, Wd = ims[0].shape[:2]; s = min(1, 1440 / max(H, Wd)); Wd = int(Wd * s) // 2 * 2; H = int(H * s) // 2 * 2
        d = f"/w/clips/{k}"; os.makedirs(d, exist_ok=True)
        for n, i in enumerate(ims):
            t = min(Wd / i.shape[1], H / i.shape[0])
            q = cv2.resize(i, (min(Wd, round(i.shape[1] * t)), min(H, round(i.shape[0] * t))), interpolation=cv2.INTER_AREA)
            o = np.zeros((H, Wd, 3), np.uint8); y = (H - q.shape[0]) // 2; x = (Wd - q.shape[1]) // 2
            o[y:y + q.shape[0], x:x + q.shape[1]] = q
            cv2.imwrite(f"{d}/{n:03d}.jpg", o, [1, 93])
    print("frames that would not open", miss)


def cmd_clips(a):
    os.makedirs(W(a, "clips"), exist_ok=True)
    C.run_in_ml("action.py", ["_frames"], a.work)
    A = json.load(open(W(a, "act.json"))); S = json.load(open(W(a, "short.json")))
    open(W(a, "clips/enc.txt"), "w").write("".join(f"{k} {A[k]['fps']}\n" for k in S))
    script = ('set -e; cd /o/clips; while read k fps; do [ -s $k.mp4 ] || ffmpeg -nostdin -v error -y -framerate $fps '
              '-i $k/%03d.jpg -vf "tpad=stop_mode=clone:stop_duration=0.8" -c:v libx264 -preset medium -crf 20 '
              '-pix_fmt yuv420p -movflags +faststart $k.mp4; done < enc.txt')
    C.run_in_server(["-c", script], a.work)
    print("clips", len(glob.glob(W(a, "clips/r*.mp4"))))


def cmd_upload(a):
    D = json.load(open(W(a, "runs.json"))); A = json.load(open(W(a, "act.json")))
    only = a.only or json.load(open(W(a, "short.json")))
    log = W(a, "clips.json"); done = json.load(open(log)) if os.path.exists(log) else {}
    C.owner()
    for k in only:
        if k in done:
            continue
        ids = [D[k][j][0] for j in A[k]["frames"]]
        loc = dt.datetime.fromisoformat(re.sub(r"\+00$", "+00:00", D[k][0][1]))
        name = "Action_" + loc.strftime("%Y%m%d_%H%M%S") + "_" + k + ".mp4"
        done[k] = C.clip_upload(W(a, "clips"), k + ".mp4", name, ids, "photo-move-action")
        json.dump(done, open(log, "w"))
    print("uploaded", len(done), flush=True)
    ok = C.clip_finish({k: done[k] for k in only})
    json.dump(done, open(log, "w"))
    print("verified", ok, "of", len(only))


def cmd_rows(a):
    D = json.load(open(W(a, "runs.json"))); A = json.load(open(W(a, "act.json"))); L = json.load(open(W(a, "clips.json")))
    skip = set(filter(None, (a.keep_all or "").split(",")))
    good, bad = [], []
    for k, d in L.items():
        if k in skip or not d.get("ok"):
            continue
        out = C.run_in_server(["-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                               "-of", "csv=p=0", "/o/clips/" + k + ".mp4"], a.work, entry="ffprobe", capture=True)
        n = int(out.strip().strip(",") or 0); x = A[k]
        (good if len(x["frames"]) + 1 <= n <= len(x["frames"]) + int(x["fps"]) + 2 else bad).append(k)
    T = [["action", j + 1, 0, D[k][j][0], "action-" + k] for k in good for j in range(len(D[k])) if j not in A[k]["keep"]]
    keep = {D[k][j][0] for k in good for j in A[k]["keep"]}
    assert not keep & {t[3] for t in T}
    json.dump(T, open(a.out, "w"))
    print("clips checked", len(good), "wrong frame count", bad, "| stills kept", len(keep), "frames to trash", len(T), "->", a.out)


def main():
    inner = {"_sheets": _sheets, "_peaksheets": _peaksheets, "_frames": _frames}
    if sys.argv[1:2] and sys.argv[1] in inner:
        return inner[sys.argv[1]]()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for n in ("runs", "sheets", "peaks", "peaksheets", "plan", "clips", "upload", "rows"):
        p = sp.add_parser(n); p.add_argument("--work", required=True)
        if n in ("peaks", "plan"): p.add_argument("--answers", required=True)
        if n == "upload": p.add_argument("--only", nargs="*")
        if n == "rows": p.add_argument("--out", required=True); p.add_argument("--keep-all")
    p = sp.add_parser("rules"); p.add_argument("--second", action="store_true")
    a = ap.parse_args()
    if a.cmd == "rules":
        return print(RULES2 if a.second else RULES1)
    if a.cmd == "sheets":
        return C.run_in_ml("action.py", ["_sheets"], a.work)
    if a.cmd == "peaksheets":
        return C.run_in_ml("action.py", ["_peaksheets"], a.work)
    {"runs": cmd_runs, "peaks": cmd_peaks, "plan": cmd_plan, "clips": cmd_clips, "upload": cmd_upload, "rows": cmd_rows}[a.cmd](a)


if __name__ == "__main__":
    main()
