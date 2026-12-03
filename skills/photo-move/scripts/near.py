#!/usr/bin/env python3
"""near.py - group look-alike shots (same moment, several takes) so one best photo per group is kept.

  near.py pairs  --work DIR       Read-only. Uses Immich's smart-search embeddings: every pair of the
                                  owner's timeline photos (not favorites, not in an album) taken up to
                                  7 h 2 min apart with cosine similarity >= 0.93 -> DIR/wide.txt
                                  (id_a|id_b|similarity|seconds apart).
  near.py group  --work DIR [--hold hold.json]
                                  Links two photos when they are <= 300 s apart and similarity >= 0.93,
                                  or when they are a clock-shift copy: 1 to 7 hours apart within 120 s
                                  of a whole hour and similarity >= 0.97 (immich-go and phones stored
                                  some copies in UTC). Linked photos form groups -> DIR/wgroups.json.
                                  Ids in --hold (e.g. action-burst photos from action.py) are left out.
  near.py sheets --work DIR       Splits big groups by time into parts of <= 10, packs whole parts into
                                  sheets of <= 30 pictures -> DIR/sheets.json and DIR/prev.txt. Then
                                  draw them with: sheets.py groups --work DIR
  near.py rules                   Prints the judging instructions given to the model with each sheet.
  near.py verdicts --work DIR --answers DIR2 [--answers DIR3 ...] --out rows.json [--check-sim 0.95]
                                  Reads answer lines "n001 G1=2 G2=1,4" (photos to KEEP per group) from
                                  every .txt file in the answer folders (first answer per sheet wins),
                                  refuses incomplete sheets, and writes trash rows for every photo not
                                  kept. With --check-sim, a photo is only listed if it is at least that
                                  similar to one kept photo of its group (the first full run used 0.95).
                                  Feed rows.json to: trash.py move --hold hold.json --log near.log
Needs IMMICH_KEY_FILE, IMMICH_USER (see common.py).
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

RULES = """Each attached image is a sheet of a family's photos, split into groups. Every picture has a colored label like G3-2 (group 3, photo 2) and a frame in its group's color. The pictures in one group were taken within a few minutes and look alike.
The owner wants ONE photo per group: the best one (sharpest, eyes open, best expression, best framing, everyone visible). Keep a second photo only if it shows a truly different moment or different people (e.g. a different person posing, a different pet, a group shot vs a single portrait). Slight changes of angle, zoom, pose, smile or lighting are NOT different: keep only the best.
Output ONLY one line per sheet, in this form, listing for every group the photo numbers to KEEP:
n001 G1=2 G2=1 G3=1,4"""
ANSWER = re.compile(r"^(n\d{3})((?:\s+G\d+=[\d,]+)+)\s*$", re.M)


def cmd_pairs(a):
    os.makedirs(a.work, exist_ok=True)
    rows = C.q(f"""create temp table b as select a.id,a."localDateTime" t from asset a
  where {C.mine()} and a.status='active' and a.type='IMAGE' and a.visibility='timeline' and not a."isFavorite"
  and not exists(select 1 from album_asset x where x."assetId"=a.id) and a."localDateTime">'2000-01-01';
create index on b(t);
select b.id,c.id,round((1-(s1.embedding<=>s2.embedding))::numeric,4),extract(epoch from c.t-b.t)::int
  from b join b c on c.t>=b.t and c.t<=b.t+interval '7 hours 2 minutes' and c.id<>b.id and (c.t>b.t or c.id>b.id)
  join smart_search s1 on s1."assetId"=b.id join smart_search s2 on s2."assetId"=c.id
  where (s1.embedding<=>s2.embedding)<0.07;""")
    with open(os.path.join(a.work, "wide.txt"), "w") as f:
        f.write("".join("|".join(r) + "\n" for r in rows))
    print("pairs", len(rows))


def cmd_group(a):
    hold = set(json.load(open(a.hold))) if a.hold else set()
    P = collections.defaultdict(set); nshift = 0
    for l in open(os.path.join(a.work, "wide.txt")):
        x, y, s, d = l.strip().split("|"); s = float(s); d = int(d)
        if x in hold or y in hold:
            continue
        shift = 3600 <= d <= 7 * 3600 + 120 and (d % 3600 < 120 or d % 3600 > 3480)
        if (d <= 300 and s >= 0.93) or (shift and s >= 0.97):
            P[x].add(y); P[y].add(x); nshift += shift and s >= 0.97
    seen, G = set(), []
    for x in P:
        if x in seen:
            continue
        st, g = [x], []
        while st:
            y = st.pop()
            if y in seen:
                continue
            seen.add(y); g.append(y); st += P[y] - seen
        G.append(g)
    json.dump({f"w{i + 1:04d}": g for i, g in enumerate(G)}, open(os.path.join(a.work, "wgroups.json"), "w"))
    print("clock-shift links", nshift, "groups", len(G), "photos", sum(map(len, G)), "extras", sum(len(g) - 1 for g in G))


def cmd_sheets(a):
    G = json.load(open(os.path.join(a.work, "wgroups.json")))
    ids = [i for g in G.values() for i in g]
    T = {}
    for k in range(0, len(ids), 5000):
        for i, t, p in C.q('select a.id,a."localDateTime",f.path from asset a join asset_file f on f."assetId"=a.id '
                           f'and f.type=\'preview\' and not f."isEdited" where a.id in ({C.ids_sql(ids[k:k + 5000])})'):
            T[i] = (t, p)
    grp = []
    for g in G.values():  # split by time into parts of at most 10
        g = sorted((i for i in g if i in T), key=lambda i: T[i][0])
        n = (len(g) + 9) // 10
        for c in range(n):
            part = g[c * len(g) // n:(c + 1) * len(g) // n]
            if len(part) > 1:
                grp.append(part)
    grp.sort(key=lambda g: T[g[0]][0])
    sheets, cur, cnt = {}, [], 0  # pack whole parts into sheets of at most 30 pictures
    for g in grp:
        if cnt + len(g) > 30:
            sheets[f"n{len(sheets) + 1:03d}"] = cur; cur = []; cnt = 0
        cur.append(g); cnt += len(g)
    if cur:
        sheets[f"n{len(sheets) + 1:03d}"] = cur
    json.dump(sheets, open(os.path.join(a.work, "sheets.json"), "w"))
    open(os.path.join(a.work, "prev.txt"), "w").write("".join(f"{i}|{T[i][1]}\n" for i in T))
    print("groups", len(grp), "sheets", len(sheets), "photos", sum(map(len, grp)), "| next: sheets.py groups --work", a.work)


def parse(text):
    return {m[1]: {int(g): [int(x) for x in v.split(",") if x] for g, v in re.findall(r"G(\d+)=([\d,]+)", m[2])}
            for m in ANSWER.finditer(text)}


def complete(S, n, o):
    """An answer is usable only if it names every group of the sheet with valid photo numbers."""
    return n in o and set(o[n]) == set(range(1, len(S[n]) + 1)) and \
        all(v and min(v) >= 1 and max(v) <= len(S[n][g - 1]) for g, v in o[n].items())


def cmd_verdicts(a):
    S = json.load(open(os.path.join(a.work, "sheets.json")))
    o = {}
    for d in a.answers:
        for f in sorted(glob.glob(os.path.join(d, "*.txt"))):
            for n, v in parse(open(f).read()).items():
                if n in S and n not in o and complete(S, n, {n: v}):
                    o[n] = v
    miss = [n for n in S if n not in o]
    rows, keep = [], collections.defaultdict(list)
    for n, gs in S.items():
        if n in miss:
            continue
        for gi, g in enumerate(gs, 1):
            k = set(o[n][gi])
            for j, i in enumerate(g, 1):
                if j in k:
                    keep[(n, gi)].append(i)
                else:
                    rows.append(["near", n, gi, i, "model-best"])
    if a.check_sim:
        pairs = [(r[3], k) for r in rows for k in keep[(r[1], r[2])]]
        best = collections.defaultdict(float)
        for x in range(0, len(pairs), 2000):
            C.ids_sql(i for pq in pairs[x:x + 2000] for i in pq)  # refuses anything that is not an asset id
            vals = ",".join(f"('{p}'::uuid,'{q}'::uuid)" for p, q in pairs[x:x + 2000])
            for i, s in C.q(f'select p.a,max(1-(s1.embedding<=>s2.embedding)) from (values {vals}) p(a,b) '
                            f'join smart_search s1 on s1."assetId"=p.a join smart_search s2 on s2."assetId"=p.b group by 1'):
                best[i] = max(best[i], float(s))
        before = len(rows)
        rows = [r for r in rows if best[r[3]] >= a.check_sim]
        print("kept back as not similar enough to a kept photo", before - len(rows))
    json.dump(rows, open(a.out, "w"))
    print("sheets answered", len(o), "of", len(S), "missing or incomplete", miss[:20], "| photos kept",
          sum(map(len, keep.values())), "to trash", len(rows), "->", a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for n in ("pairs", "group", "sheets", "verdicts"):
        p = sp.add_parser(n); p.add_argument("--work", required=True)
        if n == "group": p.add_argument("--hold")
        if n == "verdicts":
            p.add_argument("--answers", action="append", required=True); p.add_argument("--out", required=True)
            p.add_argument("--check-sim", type=float)
    sp.add_parser("rules")
    a = ap.parse_args()
    if a.cmd == "rules":
        return print(RULES)
    {"pairs": cmd_pairs, "group": cmd_group, "sheets": cmd_sheets, "verdicts": cmd_verdicts}[a.cmd](a)


if __name__ == "__main__":
    main()
