#!/usr/bin/env python3
"""dupes.py - remove the worse copy of identical photos and Google's "-edited" copies, fixing dates.

Starts from Immich's own duplicate groups (Administration > Jobs > Duplicate detection must have run).
Steps, all writing into one work folder:

  dupes.py scan    --work DIR    Read-only. Lists the owner's photos that Immich put in a duplicate
                                 group: meta.tsv, list.tsv (preview paths), paths.tsv (original paths).
  dupes.py compare --work DIR    Read-only. Runs inside the Immich ML image (OpenCV). For every pair in
                                 a group: pixel difference of the previews (pairs.tsv); for close pairs
                                 that are not "-edited" copies, the difference of the originals
                                 (full.tsv); for "-edited" copies, a structure match against the
                                 original (ncc.tsv).
  dupes.py plan    --work DIR --tz ZONE
                                 Read-only. Writes go.json (keep/remove pairs) and review.tsv (pairs a
                                 person or model should look at first), prints what is held and why.
  dupes.py apply   --work DIR --log same.log [--skip skip.json] [--go]
                                 Without --go prints only. With --go, for each pair: both items still
                                 active and the owner's, the kept file's SHA-1 on disk matches, the
                                 removed one is not a favorite; then the kept item joins the removed
                                 one's albums, gets the corrected date, a JSON line is logged, and the
                                 removed item goes to the Immich trash (force=false). Afterwards it
                                 checks statuses, corrected dates and that every kept file is intact.

Rules proven in the real run:
  Same picture: original-resolution difference (24 px block maximum) under 8. Keep the item with the
  most pixels, then the one with a motion clip, then the one with camera make, then HEIC, then the
  bigger file. Hold (never remove) when the worse copy has a motion clip and the kept one has none,
  either is not on the timeline, the worse copy has a different description, the times differ by
  more than 60 s and not by a whole time-zone shift, or the worse copy's file is 1.5x bigger at the
  same pixel count (retouch). Pairs whose names differ or whose difference is 4.3 or more go to
  review.tsv.
  Google "-edited" copy: name is the original's name plus "-edited", same month, structure match
  >= 0.90 overall and >= 0.80 in every busy 4x4 block. Hold on motion clip, visibility, description,
  or when the edit has more pixels than the original. The original is kept.
  Dates: immich-go wrote some times in UTC. When two copies differ by exactly the owner's time-zone
  offset (standard or daylight time, within 2 s), the kept item gets the local time of the copy that
  had it, with that offset.
"""
import argparse
import collections
import datetime as D
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

IMG_EXT = ("jpg", "jpeg", "png", "webp", "bmp")


def cmd_scan(a):
    os.makedirs(a.work, exist_ok=True)
    w = lambda n, rows: open(os.path.join(a.work, n), "w").write("".join("\t".join(r) + "\n" for r in rows))
    base = f"{C.mine()} and a.status='active' and a.\"deletedAt\" is null and a.type='IMAGE' and a.\"duplicateId\" is not null"
    w("list.tsv", C.q(f'select a.id,a."duplicateId",f.path from asset a join asset_file f on f."assetId"=a.id '
                      f'and f.type=\'preview\' and not f."isEdited" where {base}'))
    w("meta.tsv", C.q('select a.id,a."duplicateId",a."originalFileName",a."localDateTime" at time zone \'UTC\','
                      'coalesce(e."exifImageWidth",0),coalesce(e."exifImageHeight",0),coalesce(e."fileSizeInByte",0),'
                      'coalesce(e.make,\'\'),coalesce(e.latitude::text,\'\'),coalesce(a."livePhotoVideoId"::text,\'\'),'
                      'a."isFavorite",a.visibility,(select count(*) from album_asset x where x."assetId"=a.id),'
                      'regexp_replace(coalesce(e.description,\'\'),\'[\\t\\r\\n]\',\' \',\'g\'),coalesce(a."stackId"::text,\'\') '
                      f'from asset a left join asset_exif e on e."assetId"=a.id where {base}'))
    w("paths.tsv", C.q(f'select a.id,a."originalPath",f.path from asset a join asset_file f on f."assetId"=a.id '
                       f'and f.type=\'preview\' and not f."isEdited" where {base}'))
    print("photos in duplicate groups", sum(1 for _ in open(os.path.join(a.work, "meta.tsv"))))


def cmd_compare(a):
    C.run_in_ml("dupes.py", ["_compare"], a.work)
    for n in ("pairs.tsv", "full.tsv", "ncc.tsv"):
        print(n, sum(1 for _ in open(os.path.join(a.work, n))))


def _compare():
    """Inside the ML image: /w is the work folder, /data the library."""
    import cv2
    import numpy as np
    cv2.setNumThreads(1)
    os.chdir("/w")
    M = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in open("meta.tsv")}
    G = collections.defaultdict(list); PV = {}; OR = {}
    for l in open("list.tsv"):
        i, d, p = l.rstrip("\n").split("\t"); G[d].append(i); PV[i] = p
    for l in open("paths.tsv"):
        i, o, p = l.rstrip("\n").split("\t"); OR[i] = o
    # 1. previews, every pair in a group
    im = {}
    for i, p in PV.items():
        x = cv2.imread(p, cv2.IMREAD_COLOR)
        if x is None:
            continue
        h, w = x.shape[:2]; k = 640 / max(h, w)
        im[i] = (w / h, cv2.resize(x, (max(8, round(w * k)), max(8, round(h * k))), interpolation=cv2.INTER_AREA))
    f = lambda x, sz: cv2.GaussianBlur(cv2.resize(x, sz, interpolation=cv2.INTER_AREA), (0, 0), 1.5).astype(np.float32)
    with open("pairs.tsv", "w") as out:
        for d, v in G.items():
            v = [i for i in v if i in im]
            for x in range(len(v)):
                for y in range(x + 1, len(v)):
                    A, B = im[v[x]], im[v[y]]; r = abs(A[0] / B[0] - 1)
                    if r > 0.015:
                        out.write(f"{d}\t{v[x]}\t{v[y]}\t{round(r, 3)}\t-\t-\t-\n"); continue
                    h, w = A[1].shape[:2]; Df = np.abs(f(A[1], (w, h)) - f(B[1], (w, h))).mean(2)
                    bl = cv2.resize(Df, (max(1, w // 16), max(1, h // 16)), interpolation=cv2.INTER_AREA)
                    out.write(f"{d}\t{v[x]}\t{v[y]}\t{round(r, 3)}\t{round(float(Df.mean()), 2)}\t"
                              f"{round(float(np.percentile(bl, 99)), 2)}\t{round(float(bl.max()), 2)}\n")
    P = [l.rstrip("\n").split("\t") for l in open("pairs.tsv")]
    # 2. originals for close, non-edited pairs (previews when an original is HEIC, video or raw)
    with open("full.tsv", "w") as out:
        for d, a1, b1, r, m, p, x in P:
            if m == "-" or float(x) >= 10 or "edit" in (M[a1][2] + M[b1][2]).lower():
                continue
            ok = all(OR[i].lower().rsplit(".", 1)[-1] in IMG_EXT for i in (a1, b1))
            A, B = (cv2.imread(OR[i] if ok else PV[i], cv2.IMREAD_COLOR) for i in (a1, b1))
            if A is None or B is None:
                out.write(f"{d}\t{a1}\t{b1}\t{x}\tundecoded\t\n"); continue
            if abs((A.shape[1] / A.shape[0]) / (B.shape[1] / B.shape[0]) - 1) > .01:
                out.write(f"{d}\t{a1}\t{b1}\t{x}\tshape\t\n"); continue
            h = min(A.shape[0], B.shape[0]); w = min(A.shape[1], B.shape[1])
            g = lambda z: cv2.GaussianBlur(cv2.resize(z, (w, h), interpolation=cv2.INTER_AREA) if z.shape[:2] != (h, w) else z,
                                           (0, 0), 1.5).astype(np.int16)
            Df = np.abs(g(A) - g(B)).mean(2).astype(np.float32); s = 24
            bl = cv2.resize(Df[:h // s * s, :w // s * s], (w // s, h // s), interpolation=cv2.INTER_AREA)
            out.write(f"{d}\t{a1}\t{b1}\t{x}\t{round(float(Df.mean()), 2)}\t{round(float(bl.max()), 2)}\n")
    # 3. Google "-edited" copies against their original: normalised cross-correlation of previews
    E = collections.defaultdict(list)
    stem = lambda i: M[i][2].rsplit(".", 1)[0].lower()
    for d, a1, b1, r, m, p, x in P:
        for e, o in ((a1, b1), (b1, a1)):
            if stem(o) + "-edited" == stem(e) and M[e][3][:7] == M[o][3][:7]:
                E[e].append((float(x) if x != "-" else 999, o))

    def z(v):
        v = cv2.GaussianBlur(v.astype(np.float32), (0, 0), 1.2); mu = cv2.GaussianBlur(v, (0, 0), 8)
        s = np.sqrt(np.maximum(cv2.GaussianBlur((v - mu) ** 2, (0, 0), 8), 0) + 9); return (v - mu) / s

    def gray(i):
        g = cv2.imread(PV[i], 0)
        if g is None:
            return None
        h, w = g.shape[:2]; k = 640 / max(h, w)
        return cv2.resize(g, (max(8, round(w * k)), max(8, round(h * k))), interpolation=3), g.shape

    with open("ncc.tsv", "w") as out:
        for e, v in E.items():
            o = min(v)[1]; ga, gb = gray(e), gray(o)
            if ga is None or gb is None:
                out.write(f"{e}\t{o}\tnone\t\n"); continue
            (aa, sa), (bb, sb) = ga, gb
            if abs(sa[1] / sa[0] / (sb[1] / sb[0]) - 1) > .015:
                out.write(f"{e}\t{o}\tshape\t\n"); continue
            bb = cv2.resize(bb, (aa.shape[1], aa.shape[0]), interpolation=3)
            A, B = z(aa), z(bb)
            c = float((A * B).mean() / np.sqrt((A * A).mean() * (B * B).mean() + 1e-9))
            h, w = A.shape; blocks = []
            for i in range(4):
                for j in range(4):
                    sl = (slice(i * h // 4, (i + 1) * h // 4), slice(j * w // 4, (j + 1) * w // 4)); u, vv = A[sl], B[sl]
                    if u.std() > .35:
                        blocks.append(float((u * vv).sum() / np.sqrt((u * u).sum() * (vv * vv).sum() + 1e-9)))
            out.write(f"{e}\t{o}\t{round(c, 3)}\t{round(min(blocks) if blocks else c, 3)}\n")


def offsets(when, tzname):
    """Signed UTC offsets (hours) the zone uses on that date: its offset then, and its standard offset."""
    from zoneinfo import ZoneInfo
    z = ZoneInfo(tzname)
    now = when.replace(tzinfo=z).utcoffset().total_seconds() / 3600
    jan = D.datetime(when.year, 1, 15, 12, tzinfo=z).utcoffset().total_seconds() / 3600
    jul = D.datetime(when.year, 7, 15, 12, tzinfo=z).utcoffset().total_seconds() / 3600
    std = min(jan, jul)  # daylight time adds an hour, so standard time is the smaller offset
    return {now, std}


def shift(dt_s, when, tzname):
    """If dt_s (seconds) is a whole-zone clock shift on that date, return the offset in hours, else None."""
    for off in offsets(when, tzname):
        if off and abs(abs(dt_s) - abs(off) * 3600) <= 2:
            return off
    return None


def iso_with(when, off):
    s = "-" if off < 0 else "+"
    return when.strftime("%Y-%m-%dT%H:%M:%S.000") + "%s%02d:%02d" % (s, int(abs(off)), int(abs(off) * 60) % 60)


def cmd_plan(a):
    W = lambda n: os.path.join(a.work, n)
    M = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in open(W("meta.tsv"))}
    t = lambda r: D.datetime.fromisoformat(r[3][:19])
    px = lambda r: int(r[4]) * int(r[5])
    score = lambda r: (px(r), r[9] != "", r[7] != "", r[2].lower().endswith("heic"), int(r[6] or 0))
    stem = lambda n: re.sub(r"\(\d+\)$", "", n.rsplit(".", 1)[0]).lower()
    out, review, hold = [], [], collections.Counter()
    # same picture
    G = collections.defaultdict(dict)
    for l in open(W("full.tsv")):
        d, x1, y1, s, m, x = l.rstrip("\n").split("\t")
        if x and float(x) < 8 and x1 in M and y1 in M:
            G[d][frozenset((x1, y1))] = float(x)
    for d, E in G.items():
        ids = sorted({i for e in E for i in e}, key=lambda i: score(M[i]), reverse=True); gone = set()
        for ki, k in enumerate(ids):
            if k in gone:
                continue
            for r in ids[ki + 1:]:
                if r in gone or frozenset((k, r)) not in E:
                    continue
                K, R = M[k], M[r]; dts = (t(K) - t(R)).total_seconds(); why = None
                off = shift(dts, t(R), a.tz) if abs(dts) > 60 else None
                if R[9] and not K[9]: why = "motion clip"
                elif R[11] != "timeline" or K[11] != "timeline": why = "visibility"
                elif R[13] and R[13] != K[13]: why = "description"
                elif abs(dts) > 60 and off is None: why = "date differs"
                elif int(R[6]) > int(K[6]) * 1.5 and px(K) == px(R) and not K[2].lower().endswith("heic"): why = "bigger file"
                if why:
                    hold["same: " + why] += 1; continue
                fix = None
                if off is not None and (dts > 0) == (off < 0):  # the kept item shows UTC, the removed one local time
                    fix = iso_with(t(R), off)
                gone.add(r)
                o = dict(kind="same", keep=k, rm=r, x=E[frozenset((k, r))], kn=K[2], rn=R[2], kd=K[3], rd=R[3], fix=fix,
                         gps=bool(R[8] and not K[8]))
                out.append(o)
                if stem(K[2]) != stem(R[2]) or o["x"] >= 4.3:
                    review.append(o)
    # Google "-edited" copies
    taken = {o["rm"] for o in out} | {o["keep"] for o in out}
    for l in open(W("ncc.tsv")):
        e_, o_, c, m = l.rstrip("\n").split("\t")
        if c in ("shape", "none") or float(c) < .9 or float(m) < .8:
            hold["edited: no match"] += 1; continue
        if e_ in taken or o_ in {x["rm"] for x in out}:
            continue
        e, o = M[e_], M[o_]
        if e[9] and not o[9]: hold["edited: motion clip"] += 1; continue
        if e[11] != "timeline" or o[11] != "timeline": hold["edited: visibility"] += 1; continue
        if e[13] and e[13] != o[13]: hold["edited: description"] += 1; continue
        if px(e) > px(o): hold["edited: edit has more pixels"] += 1; continue
        dts = (t(o) - t(e)).total_seconds(); fix = None
        if abs(dts) > 60:
            off = shift(dts, t(e), a.tz)
            if off is None or (dts > 0) != (off < 0):
                hold["edited: date differs"] += 1; continue
            fix = iso_with(t(e), off)
        out.append(dict(kind="edited", keep=o_, rm=e_, x=float(c), kn=o[2], rn=e[2], kd=o[3], rd=e[3], fix=fix,
                        gps=bool(e[8] and not o[8])))
    assert not {o["keep"] for o in out} & {o["rm"] for o in out}
    json.dump(out, open(W("go.json"), "w"))
    with open(W("review.tsv"), "w") as f:
        f.write("".join(f"{o['keep']}\t{o['rm']}\t{o['kn']}\t{o['rn']}\t{o['x']}\n" for o in review))
    print("remove", len(out), dict(collections.Counter(o["kind"] for o in out)), "date fixes", sum(bool(o["fix"]) for o in out),
          "GPS only on removed copy", sum(o["gps"] for o in out), "| review first", len(review), "| held", dict(hold))


def cmd_apply(a):
    P = json.load(open(os.path.join(a.work, "go.json")))
    skip = set(json.load(open(a.skip))) if a.skip else set()
    P = [x for x in P if x["keep"] not in skip and x["rm"] not in skip]
    me = C.owner()
    S = {r[0]: r[1:] for r in C.q(f'select a.id,a.status,a."ownerId",a."originalPath",encode(a.checksum,\'hex\'),a."isFavorite" '
                                   f'from asset a where a.id in ({C.ids_sql({i for x in P for i in (x["keep"], x["rm"])})})')}
    n = bad = fixes = albums = 0
    for x in P:
        k, r = x["keep"], x["rm"]
        sk, sr = S.get(k), S.get(r)
        if not sk or not sr or sk[0] != "active" or sr[0] != "active" or sk[1] != me or sr[1] != me or sr[4] == "t" \
                or C.sha1_file(C.host_path(sk[2])) != sk[3]:
            bad += 1; print("SKIP", x["kn"], x["rn"]); continue
        if not a.go:
            n += 1; fixes += bool(x["fix"]); continue
        alb = {q["id"] for q in C.api("GET", "/albums?assetId=" + r)} - {q["id"] for q in C.api("GET", "/albums?assetId=" + k)}
        for q in alb:
            C.api("PUT", f"/albums/{q}/assets", {"ids": [k]}); albums += 1
        if x["fix"]:
            C.api("PUT", "/assets/" + k, {"dateTimeOriginal": x["fix"]}); fixes += 1
        C.log_json(a.log, {"keep": k, "rm": r, "kind": x["kind"], "old": x["kd"], "fix": x["fix"], "alb": list(alb),
                           "t": time.strftime("%F %T")})
        C.api("DELETE", "/assets", {"ids": [r], "force": False}); n += 1
    print("trashed" if a.go else "would trash", n, "skipped", bad, "date fixes", fixes, "albums copied", albums)
    if not a.go:
        print("dry run: add --go"); return
    time.sleep(60)
    done = [x for x in P if x["rm"] in S]
    rm, kp = C.ids_sql(x["rm"] for x in done), C.ids_sql(x["keep"] for x in done)
    print("removed now", C.q(f"select status,count(*) from asset where id in ({rm}) group by 1"),
          "kept now", C.q(f"select status,count(*) from asset where id in ({kp}) group by 1"))
    want = {x["keep"]: x["fix"][:19] for x in done if x["fix"]}
    got = {r[0]: r[1] for r in C.q(f"select id,to_char(\"localDateTime\" at time zone 'UTC','YYYY-MM-DD\"T\"HH24:MI:SS') "
                                   f"from asset where id in ({C.ids_sql(want)})")} if want else {}
    print("dates right", sum(got.get(i) == v for i, v in want.items()), "of", len(want))
    intact = sum(C.sha1_file(C.host_path(p)) == c for p, c in C.q(f'select "originalPath",encode(checksum,\'hex\') from asset where id in ({kp})'))
    print("kept files intact", intact, "of", len({x['keep'] for x in done}))


def main():
    if sys.argv[1:2] == ["_compare"]:
        return _compare()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for n in ("scan", "compare", "plan", "apply"):
        p = sp.add_parser(n); p.add_argument("--work", required=True)
        if n == "plan": p.add_argument("--tz", required=True, help="owner's time zone, e.g. America/New_York")
        if n == "apply":
            p.add_argument("--log", required=True); p.add_argument("--skip", help="JSON list of ids to leave alone")
            p.add_argument("--go", action="store_true")
    a = ap.parse_args()
    {"scan": cmd_scan, "compare": cmd_compare, "plan": cmd_plan, "apply": cmd_apply}[a.cmd](a)


if __name__ == "__main__":
    main()
