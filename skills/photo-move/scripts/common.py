"""Shared helpers for the photo-move scripts. Not run on its own.

Run the scripts on the machine that runs Immich's Docker containers.
Settings come from environment variables (every script also accepts them):

  IMMICH_URL       Immich address as seen from this machine (default http://localhost:2283)
  IMMICH_KEY_FILE  file holding the library owner's API key (required)
  IMMICH_USER      the owner's Immich user name; the key must belong to this user (required)
  IMMICH_LIBRARY   host folder that Immich mounts as /data (required for disk checks and Docker steps)
  IMMICH_PG        Postgres container name (default immich_postgres)
  IMMICH_SERVER    server container name, used for its ffmpeg (default immich_server)
  IMMICH_ML        machine-learning container name, used for its Python + OpenCV (default immich_machine_learning)

Every query is limited to the owner of the API key, so another user's photos are never touched.
"""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
SCRIPTS = os.path.dirname(os.path.abspath(__file__))


def env(name, default=None, required=False):
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"Set {name} first (see the top of common.py).")
    return v


def url():
    return env("IMMICH_URL", "http://localhost:2283").rstrip("/") + "/api"


def key():
    return open(env("IMMICH_KEY_FILE", required=True)).read().strip()


def library():
    return env("IMMICH_LIBRARY", required=True).rstrip("/")


def host_path(p):
    """Immich stores paths as /data/...; turn one into the path on this machine."""
    return library() + p[len("/data"):] if p.startswith("/data/") else p


def ids_sql(ids):
    """Quote a list of asset ids for SQL. Refuses anything that is not a plain UUID."""
    ids = list(ids)
    bad = [i for i in ids if not UUID.match(str(i))]
    if bad:
        sys.exit(f"Not an asset id: {bad[:3]}")
    return ",".join(f"'{i}'" for i in ids) or "NULL"


def q_raw(sql):
    """Run SQL in the Immich database and return psql's raw output (unaligned, tab-separated)."""
    pg = env("IMMICH_PG", "immich_postgres")
    p = subprocess.run(["docker", "exec", "-i", pg, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres",
                        "-d", "immich", "-qAt", "-F", "\t"], input=sql, capture_output=True, text=True)
    if p.returncode:
        sys.exit("SQL failed: " + p.stderr[-500:])
    return p.stdout


def q(sql):
    """Run SQL in the Immich database. Returns rows as lists of strings."""
    return [l.split("\t") for l in q_raw(sql).splitlines() if l]


def api(method, path, body=None, ctype="application/json", timeout=300):
    data = body if isinstance(body, bytes) else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(url() + path, data=data, method=method,
                               headers={"x-api-key": key(), "Content-Type": ctype, "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as x:
        t = x.read()
        return json.loads(t) if t else {}


_owner = None


def owner():
    """The API key's user id, after checking the key belongs to IMMICH_USER."""
    global _owner
    if _owner is None:
        me = api("GET", "/users/me")
        want = env("IMMICH_USER", required=True)
        if me["name"] != want:
            sys.exit(f"The API key belongs to {me['name']!r}, not {want!r}. Stopping.")
        _owner = me["id"]
    return _owner


def mine():
    """SQL condition: asset a belongs to the key's owner."""
    return f"a.\"ownerId\"='{owner()}'"


def sha1_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while b := f.read(4 << 20):
            h.update(b)
    return h.hexdigest()


def ms(d):
    """Immich video duration as milliseconds (accepts '0:01:02.5' or a number of ms)."""
    try:
        if ":" in str(d):
            h, m, s = str(d).split(":")
            return int((int(h) * 3600 + int(m) * 60 + float(s)) * 1000)
        return int(float(d or 0))
    except ValueError:
        return 0


def upload(data, filename, created_iso, device_id, device_asset_id, extra=None, ctype="application/octet-stream"):
    """POST /assets with the file bytes. Returns (http status, response json or error text)."""
    sha = hashlib.sha1(data).hexdigest()
    f = {"deviceAssetId": device_asset_id, "deviceId": device_id, "fileCreatedAt": created_iso,
         "fileModifiedAt": created_iso, "filename": filename}
    f.update(extra or {})
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in f.items())
    qn = filename.replace('"', "%22")
    body += (f'--{b}\r\nContent-Disposition: form-data; name="assetData"; filename="{qn}"\r\n'
             f'Content-Type: {ctype}\r\n\r\n').encode() + data + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request(url() + "/assets", body, {"x-api-key": key(), "x-immich-checksum": sha,
                               "Content-Type": "multipart/form-data; boundary=" + b, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=300) as x:
            return x.status, json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:300]
    except Exception as e:
        return 0, repr(e)[:300]


def image_of(container):
    return subprocess.run(["docker", "inspect", "-f", "{{.Image}}", container],
                          capture_output=True, text=True, check=True).stdout.strip()


def run_in_ml(script, args, work, cpus="4"):
    """Run one of these scripts inside the Immich ML image (it has Python, numpy and OpenCV).
    The library is mounted read-only at /data, this folder at /s, and the work folder at /w."""
    img = image_of(env("IMMICH_ML", "immich_machine_learning"))
    subprocess.run(["docker", "run", "--rm", "--network", "none", "--cpus", cpus, "--entrypoint", "python",
                    "-v", library() + ":/data:ro", "-v", SCRIPTS + ":/s:ro", "-v", os.path.abspath(work) + ":/w",
                    img, "/s/" + script] + args, check=True)


def run_in_server(args, work, entry="sh", cpus="4", capture=False):
    """Run a command inside the Immich server image (it has ffmpeg and ffprobe). Library at /data
    (read-only), work folder at /o. With capture=True returns the command's output."""
    img = image_of(env("IMMICH_SERVER", "immich_server"))
    p = subprocess.run(["docker", "run", "--rm", "--network", "none", "--cpus", cpus, "--entrypoint", entry,
                        "-v", library() + ":/data:ro", "-v", os.path.abspath(work) + ":/o", img] + args,
                       check=True, capture_output=capture, text=capture)
    return p.stdout if capture else None


def clip_upload(work, src_name, out_name, source_ids, device_id):
    """Upload a clip made from existing photos/videos, dated like the first source item.
    Step 1 of 2 (step 2 is clip_finish). Remuxes with creation_time set (ffmpeg -c copy) and uploads.
    work is the host folder holding src_name. Returns a dict for the caller's log."""
    rows = q('select a.id,a.status,to_char(a."localDateTime" at time zone \'UTC\',\'YYYY-MM-DD"T"HH24:MI:SS\'),'
             'to_char(e."dateTimeOriginal" at time zone \'UTC\',\'YYYY-MM-DD"T"HH24:MI:SS\'),e.latitude,e.longitude '
             f'from asset a join asset_exif e on e."assetId"=a.id where a.id in ({ids_sql(source_ids)}) and {mine()} '
             'order by a."localDateTime"')
    if len(rows) != len(set(source_ids)) or any(r[1] != "active" for r in rows):
        raise RuntimeError(f"source items missing or not active: {source_ids}")
    first = rows[0]
    loc = dt.datetime.fromisoformat(first[2])
    utc = dt.datetime.fromisoformat(first[3] or first[2])
    off = round((loc - utc).total_seconds() / 60)
    sign = "-" if off < 0 else "+"
    dto = loc.strftime("%Y-%m-%dT%H:%M:%S.000") + "%s%02d:%02d" % (sign, abs(off) // 60, abs(off) % 60)
    gps = next(((r[4], r[5]) for r in rows if r[4]), None)
    run_in_server(["-nostdin", "-v", "error", "-y", "-i", "/o/" + src_name, "-c", "copy", "-movflags", "+faststart",
                   "-metadata", "creation_time=" + utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "/o/" + out_name],
                  work, entry="ffmpeg")
    data = open(os.path.join(work, out_name), "rb").read()
    st, r = upload(data, out_name, utc.strftime("%Y-%m-%dT%H:%M:%S.000Z"), device_id, out_name, ctype="video/mp4")
    if st not in (200, 201):
        raise RuntimeError(f"upload failed {st} {r}")
    return {"id": r["id"], "name": out_name, "sha1": hashlib.sha1(data).hexdigest(), "local": loc.isoformat(),
            "dto": dto, "gps": gps, "src": list(source_ids)}


def clip_finish(done, album=None):
    """Step 2: wait until Immich has read every new clip's metadata (or our date gets overwritten), set
    dateTimeOriginal with the source's UTC offset and its GPS, add to the album, then read each row back
    and set d["ok"] only if owner, type, checksum and local time all match. done: {key: dict from clip_upload}."""
    new = [d["id"] for d in done.values()]
    for _ in range(60):
        if q(f'select count(*) from asset_exif where "assetId" in ({ids_sql(new)})')[0][0] == str(len(new)):
            break
        time.sleep(5)
    time.sleep(10)
    for d in done.values():
        if d.get("dated"):
            continue
        b = {"dateTimeOriginal": d["dto"]}
        if d["gps"]:
            b.update(latitude=float(d["gps"][0]), longitude=float(d["gps"][1]))
        api("PUT", "/assets/" + d["id"], b)
        d["dated"] = 1
    if album:
        api("PUT", f"/albums/{album}/assets", {"ids": new})
    time.sleep(20)
    for d in done.values():
        x = q("select a.status,a.type,encode(a.checksum,'hex'),to_char(a.\"localDateTime\" at time zone 'UTC',"
              f"'YYYY-MM-DD\"T\"HH24:MI:SS'),a.\"ownerId\" from asset a where a.id='{d['id']}'")[0]
        d["ok"] = (x[0] == "active" and x[1] == "VIDEO" and x[2] == d["sha1"] and x[3] == d["local"][:19]
                   and x[4] == owner())
        if not d["ok"]:
            print("NOT VERIFIED", d["name"], x, d["local"], flush=True)
    return sum(1 for d in done.values() if d["ok"])


def log_json(path, obj):
    with open(path, "a") as f:
        f.write(json.dumps(obj) + "\n")
        f.flush()
