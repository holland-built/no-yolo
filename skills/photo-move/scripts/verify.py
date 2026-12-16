#!/usr/bin/env python3
"""verify.py - prove every Takeout file reached Immich, upload any that did not, and check the stored files.

  verify.py zips --zips 'GLOB' --expect N --out missing.tsv
      Read-only. SHA-1 of every non-.json file inside the zips, compared with the owner's live (not trashed)
      Immich checksums. Writes missing.tsv (sha1, size, zip name, path inside zip) and prints the counts.
  verify.py fill --zips 'GLOB' --expect N --missing missing.tsv --log fill.log [--limit N] [--go]
      Uploads the missing files straight from the zips. Adds only, never deletes. Date comes from
      Google's .json sidecar (photoTakenTime), else from a date in the file name, else the
      "Photos from YYYY" folder (Jan 1, noon), else the zip entry's time. Items Google had in its
      trash are skipped; items Google had archived go to Immich's archive. Every result is logged
      (sha1, http status, date source, reply, path) so it can be undone. Without --go: prints what
      it would send. Stops after 25 failures. Rerun "zips" after to confirm nothing is missing.
  verify.py disk --log disk.out
      Read-only. SHA-1 of every stored original of the owner, compared with Immich's checksum.
      A file that cannot be opened is looked up again at its current path and re-hashed once,
      because Immich moves files while its storage-template job runs. Exits 1 if any file is BAD.
Needs IMMICH_KEY_FILE, IMMICH_USER, IMMICH_LIBRARY (see common.py). Run on the Immich host.
"""
import argparse
import ast
import collections
import datetime
import glob
import hashlib
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

OK_EXT = {".jpg", ".jpeg", ".png", ".heic", ".mp4", ".mov", ".dng", ".3gpp", ".m4v", ".gif", ".3gp"}


def zip_list(pattern, expect):
    zs = sorted(glob.glob(pattern))
    if len(zs) != expect:
        sys.exit(f"expected {expect} zips, found {len(zs)}")
    return zs


def cmd_zips(a):
    allrows = {r[0]: r[1:] for r in C.q(f'select encode(a.checksum,\'hex\'),a.status,a."deletedAt" is not null '
                                         f'from asset a where {C.mine()}')}
    # Only a live asset counts as proof. A match that sits in Immich's trash would vanish when the
    # trash is emptied, so it is listed as missing and counted separately.
    have = {d: v for d, v in allrows.items() if v[0] == "active" and v[1] == "f"}
    in_trash = 0
    seen, n = {}, 0
    with open(a.out, "w") as miss:
        for p in zip_list(a.zips, a.expect):
            with zipfile.ZipFile(p) as z:
                for i in z.infolist():
                    if i.is_dir() or i.filename.lower().endswith(".json"):
                        continue
                    h = hashlib.sha1()
                    with z.open(i) as f:
                        while b := f.read(4 << 20):
                            h.update(b)
                    d = h.hexdigest(); n += 1
                    if d not in have and d not in seen:
                        in_trash += d in allrows
                        miss.write(f"{d}\t{i.file_size}\t{os.path.basename(p)}\t{i.filename!r}\n")
                    seen[d] = seen.get(d, 0) + 1
            print(os.path.basename(p), "read", n, flush=True)
    print("files", n, "unique", len(seen), "in Immich", sum(d in have for d in seen),
          "NOT in Immich", sum(d not in have for d in seen),
          "Immich items not in zips", sum(d not in seen for d in have), "Immich total", len(have))
    print("status", collections.Counter(tuple(v) for v in allrows.values()))
    if in_trash:
        print("of the missing,", in_trash, "match only an item that is trashed or deleted in Immich: restore those, do not empty the trash")


def cmd_fill(a):
    rows = []
    for l in open(a.missing):
        p = l.rstrip("\n").split("\t")
        rows.append((p[0], int(p[1]), p[2], ast.literal_eval(p[3])))
    done = set()
    if os.path.exists(a.log):
        done = {l.split("\t")[0] for l in open(a.log) if l.split("\t")[1] in ("201", "200")}
    zips, index = {}, {}
    for path in zip_list(a.zips, a.expect):
        n = os.path.basename(path)
        zips[n] = zipfile.ZipFile(path)
        for i in zips[n].infolist():
            if i.filename.endswith(".json"):
                index[i.filename] = (n, i)

    def sidecar(path):
        # Google names the .json after the photo, cut to 46 characters, with "(1)" moved to the end.
        d, name = os.path.split(path)
        num = ""
        stem, ext = os.path.splitext(name)
        m = re.search(r"\((\d+)\)$", stem)
        if m:
            num = m[0]; stem = stem[:m.start()]
        stem = re.sub(r"-edited$", "", stem)
        for base in (stem + ext, stem + ext.upper(), stem + ".HEIC", stem + ".heic", stem + ".JPG", stem + ".jpg", stem + ".PNG"):
            for c in ((base + ".supplemental-metadata")[:46] + num + ".json", base + num + ".json", stem + num + ext + ".json"):
                hit = index.get(d + "/" + c)
                if hit:
                    return json.loads(zips[hit[0]].read(hit[1]))
        return None

    c = collections.Counter()
    if a.go:
        C.owner()
    log = open(a.log, "a") if a.go else None
    for sha, size, zn, path in rows:
        if sha in done:
            continue
        if c["sent"] >= a.limit:
            break
        name = os.path.basename(path)
        data = zips[zn].read(path)
        if "." not in name and (data[4:12] == b"ftypqt  " or data[4:8] == b"wide"):
            name += ".MOV"
        if os.path.splitext(name)[1].lower() not in OK_EXT:
            c["skipped: odd type"] += 1; print("skipped", path); continue
        if hashlib.sha1(data).hexdigest() != sha:
            c["fingerprint changed"] += 1; continue
        meta = sidecar(path)
        if meta and meta.get("trashed"):
            c["skipped: in Google trash"] += 1; continue
        ts = int((meta or {}).get("photoTakenTime", {}).get("timestamp", 0))
        if ts:
            when = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc); src = "json"
        else:
            m = re.search(r"Photos from (\d{4})", path)
            d = re.search(r"(20\d\d)(\d\d)(\d\d)[_-]?(\d\d)(\d\d)(\d\d)", name)
            src = "name" if d else "year"
            try:
                when = datetime.datetime(*map(int, d.groups())) if d else datetime.datetime(int(m[1]), 1, 1, 12) if m else None
            except ValueError:
                when = datetime.datetime(int(m[1]), 1, 1, 12) if m else None
            if when is None:
                when = datetime.datetime(*zips[zn].getinfo(path).date_time); src = "zip"
        iso = when.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        extra = {"visibility": "archive"} if meta and meta.get("archived") else {}
        if not a.go:
            c["would send"] += 1; c["date from " + src] += 1
            print("would upload", name, iso, src, extra or "")
            continue
        code, txt = C.upload(data, name, iso, "takeout-fill", f"fill-{sha}", extra)
        c["sent"] += 1; c[f"http {code}"] += 1; c["date from " + src] += 1
        log.write(f"{sha}\t{code}\t{src}\t{json.dumps(txt) if not isinstance(txt, str) else txt}\t{path!r}\n"); log.flush()
        if code not in (200, 201) and c["sent"] - c["http 201"] - c["http 200"] > 25:
            print("too many failures, stopping"); break
    print(dict(c), "(dry run, add --go to upload)" if not a.go else "")


def cmd_disk(a):
    out = open(a.log, "w")  # problem files only
    rows = C.q(f'select a.id,encode(a.checksum,\'hex\'),a."originalPath" from asset a where {C.mine()} order by 3')
    ok = bad = 0
    retry = []
    for i, want, p in rows:
        try:
            if C.sha1_file(C.host_path(p)) == want:
                ok += 1
            else:
                bad += 1; out.write(f"DIFFERENT\t{i}\t{p}\n")
        except OSError:
            retry.append(i)
        if (ok + bad + len(retry)) % 5000 == 0:
            print("checked", ok + bad + len(retry), flush=True)
    for i, want, p in (C.q(f'select a.id,encode(a.checksum,\'hex\'),a."originalPath" from asset a '
                           f'where a.id in ({C.ids_sql(retry)})') if retry else []):
        try:
            h = C.sha1_file(C.host_path(p))
        except OSError as e:
            h = str(e)
        if h == want:
            ok += 1
        else:
            bad += 1; out.write(f"BAD\t{i}\t{p}\t{h}\n")
    print("OK", ok, "BAD", bad, "re-read after move", len(retry), "details in", a.log)
    if bad:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    z = sp.add_parser("zips"); z.add_argument("--zips", required=True); z.add_argument("--expect", type=int, required=True)
    z.add_argument("--out", required=True)
    f = sp.add_parser("fill"); f.add_argument("--zips", required=True); f.add_argument("--expect", type=int, required=True)
    f.add_argument("--missing", required=True); f.add_argument("--log", required=True)
    f.add_argument("--limit", type=int, default=10**9); f.add_argument("--go", action="store_true")
    d = sp.add_parser("disk"); d.add_argument("--log", required=True)
    a = ap.parse_args()
    {"zips": cmd_zips, "fill": cmd_fill, "disk": cmd_disk}[a.cmd](a)


if __name__ == "__main__":
    main()
