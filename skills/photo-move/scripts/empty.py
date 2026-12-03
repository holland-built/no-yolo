#!/usr/bin/env python3
"""empty.py - permanently delete what is in the owner's Immich trash. Only after the owner says yes.

  empty.py --list emptied-YYYYMMDD.txt            (no --yes: writes the list and prints counts only)
  empty.py --list emptied-YYYYMMDD.txt --yes      (writes the list, then empties the trash)
The list (id|type|original path|sha1|size) is written BEFORE anything is deleted, so there is a
record of exactly what went. Then POST /api/trash/empty (this empties only the key owner's trash),
and every 30 s for up to 20 minutes it counts the listed rows still in the database; at the end it
reports rows left and files still on disk (both should be 0).
This cannot be undone. Use a new --list file name each time; an existing file is refused.
Needs IMMICH_KEY_FILE, IMMICH_USER, IMMICH_LIBRARY (see common.py).
"""
import argparse
import collections
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", required=True)
    ap.add_argument("--yes", action="store_true", help="the owner said yes to permanent deletion")
    a = ap.parse_args()
    if os.path.exists(a.list):
        sys.exit(f"{a.list} exists; pick a new name so the old record is kept")
    rows = C.q(f'select a.id,a.type,a."originalPath",encode(a.checksum,\'hex\'),coalesce(e."fileSizeInByte",0) '
               f'from asset a left join asset_exif e on e."assetId"=a.id where {C.mine()} and a.status=\'trashed\'')
    with open(a.list, "w") as f:
        f.write("".join("|".join(r) + "\n" for r in rows))
    print("in trash", len(rows), dict(collections.Counter(r[1] for r in rows)),
          "GB", round(sum(int(r[4]) for r in rows) / 1e9, 2), "list", a.list)
    if not rows or not a.yes:
        if rows: print("nothing deleted; rerun with --yes after the owner agrees")
        return
    C.api("POST", "/trash/empty", b"")
    left = str(len(rows))
    for _ in range(40):
        time.sleep(30)
        left = C.q(f"select count(*) from asset where id in ({C.ids_sql(r[0] for r in rows)})")[0][0]
        if left == "0":
            break
    files = sum(os.path.exists(C.host_path(r[2])) for r in rows)
    print("rows left", left, "files left", files)


if __name__ == "__main__":
    main()
