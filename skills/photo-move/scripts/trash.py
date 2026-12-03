#!/usr/bin/env python3
"""trash.py - move chosen items to the owner's Immich trash (30 days, restorable), logging each one first.

  trash.py move --log STEP.log [--hold hold.json] [--go]  < rows.json
      rows.json is a JSON list of rows [step, sheet_or_number, group, asset_id, decided_by]
      (the format every other script writes). An item is trashed only if it is still active,
      belongs to the key's owner, is NOT a favorite and is NOT in any album; items listed in
      --hold (a JSON list of ids, e.g. every photo of an action burst) are never trashed.
      Before trashing, one JSON line per item goes to the log: id, row, sha1, path, size, motion
      clip id and size, who decided, time. Then DELETE /api/assets with force=false in batches of
      200, and the statuses are read back. Without --go it only prints the counts.
  trash.py restore --log STEP.log [--go]  < ids.json
      Brings items back from the trash. Refuses any id that is not in that step's log.
      Appends "# RESTORED <id>" to the log.
Nothing here deletes permanently; empty.py does that, only on the owner's explicit yes.
"""
import argparse
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def state(ids):
    rows = C.q('select a.id,a.status,a."ownerId",a."isFavorite",(select count(*) from album_asset x where x."assetId"=a.id),'
               'encode(a.checksum,\'hex\'),a."originalPath",coalesce(e."fileSizeInByte",0),coalesce(a."livePhotoVideoId"::text,\'\'),'
               'coalesce((select le."fileSizeInByte" from asset_exif le where le."assetId"=a."livePhotoVideoId"),0) '
               f'from asset a left join asset_exif e on e."assetId"=a.id where a.id in ({C.ids_sql(ids)})')
    return {r[0]: r[1:] for r in rows}


def cmd_move(a):
    rows = json.load(sys.stdin)
    by = {r[3]: r for r in rows}
    hold = set(json.load(open(a.hold))) if a.hold else set()
    s = state(by)
    me = C.owner()
    why = collections.Counter()
    go = []
    for i in by:
        v = s.get(i)
        if not v: why["not found"] += 1
        elif v[0] != "active": why["not active"] += 1
        elif v[1] != me: why["other owner"] += 1
        elif v[2] == "t": why["favorite"] += 1
        elif v[3] != "0": why["in an album"] += 1
        elif i in hold: why["on hold list"] += 1
        else: go.append(i)
    print("asked", len(by), "eligible", len(go), "skipped", dict(why),
          "GB", round(sum(int(s[i][6]) + int(s[i][8]) for i in go) / 1e9, 2))
    if not go or not a.go:
        if go: print("dry run: add --go to trash them")
        return
    with open(a.log, "a") as f:
        for i in go:
            r = by[i]
            f.write(json.dumps({"id": i, "step": r[0], "n": r[1], "group": r[2], "sha1": s[i][4], "path": s[i][5],
                                "size": int(s[i][6]), "live": s[i][7], "livesize": int(s[i][8]), "by": r[4],
                                "t": time.strftime("%F %T")}) + "\n")
    for k in range(0, len(go), 200):
        C.api("DELETE", "/assets", {"ids": go[k:k + 200], "force": False}, timeout=120)
    time.sleep(3)
    n = state(go)
    print("now", collections.Counter(v[0] for v in n.values()), "log", a.log)


def cmd_restore(a):
    ids = json.load(sys.stdin)
    C.ids_sql(ids)
    logged = open(a.log).read()
    missing = [i for i in ids if i not in logged]
    if missing:
        sys.exit(f"not in {a.log}, refusing: {missing[:5]}")
    if not a.go:
        print("would restore", len(ids), "(add --go)"); return
    C.api("POST", "/trash/restore/assets", {"ids": ids})
    time.sleep(3)
    print("now", collections.Counter(v[0] for v in state(ids).values()))
    with open(a.log, "a") as f:
        f.write("".join("# RESTORED " + i + "\n" for i in ids))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("move"); m.add_argument("--log", required=True); m.add_argument("--hold"); m.add_argument("--go", action="store_true")
    r = sp.add_parser("restore"); r.add_argument("--log", required=True); r.add_argument("--go", action="store_true")
    a = ap.parse_args()
    {"move": cmd_move, "restore": cmd_restore}[a.cmd](a)


if __name__ == "__main__":
    main()
