#!/usr/bin/env python3
"""junk.py - find screenshots, saved web pictures, receipts, blurry and black shots, and tiny videos,
put them on numbered sheets for two independent judges, and turn the answers into trash rows.

  junk.py export   --work DIR [--clip-model NAME]
      Read-only. For the owner's active timeline items writes DIR/meta.csv (name, camera, size, faces,
      albums, OCR text...), DIR/sim.txt (similarity of each photo to ~38 text prompts such as "a
      screenshot of a phone screen", using Immich's own CLIP model) and DIR/blur.txt (sharpness and
      brightness of each preview, measured in the ML image). NAME defaults to the model in Immich's
      settings.
  junk.py classify --work DIR
      Read-only. Applies the proven rules to sort items into candidate piles -> DIR/cats.json, and
      prints the count and MB of each pile. Favorites and album items are always "skip_fav_album".
  junk.py plan     --work DIR --sheets SDIR [--ids ids.json] [--prefix s]
      Puts the candidates (all piles that were judged in the real run, or the JSON id list given)
      on sheets of 30, ordered by date and name -> SDIR/sheets.json and SDIR/prev.txt. Draw them with:
      sheets.py numbered --work SDIR
  junk.py nocam    --work DIR --seen SDIR [--seen SDIR2 ...] --out ids.json
      Photos with no camera make (screenshots, saves) that no sheet has shown yet; the real run
      missed 2,390 of these because the first pass only looked at PNG files.
  junk.py rules [--strict]
      Prints the judging instructions (J junk / K keep / U unsure). --strict is the second, harder
      pass the owner asked for when too many screenshots were still kept.
  junk.py verdicts --sheets SDIR --j1 DIR1 --j2 DIR2 --out rows.json --disputed disputed.json
      Reads "s001 n=30 J=1,2,5 U=7" lines from two judges' .txt files. A picture becomes a trash row
      only when BOTH judges said J; any other J or U goes to disputed.json for the owner to decide.
      Feed rows.json to: trash.py move --log junk.log
Needs IMMICH_KEY_FILE, IMMICH_USER, IMMICH_LIBRARY (see common.py).
"""
import argparse
import collections
import csv
import glob
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

csv.field_size_limit(10 ** 7)

PROMPTS = {
    'screenshot': 'a screenshot of a phone screen', 'textmsg': 'a screenshot of a text message conversation',
    'social': 'a screenshot of a social media post', 'map': 'a screenshot of a map with directions',
    'shop': 'a screenshot of an online shopping page', 'meme': 'a meme with text caption', 'quote': 'an inspirational quote graphic',
    'receipt': 'a photo of a receipt', 'document': 'a photo of a paper document or form',
    'screenpic': 'a photo of a computer monitor or tv screen', 'label': 'a close-up of a product label or barcode',
    'pricetag': 'a product on a store shelf with a price tag', 'parking': 'a photo of a parking spot number sign',
    'flyer': 'a flyer or invitation graphic', 'whiteboard': 'a whiteboard with writing', 'blurry': 'a blurry out of focus photo',
    'pocket': 'an accidental photo of the floor or a pocket', 'finger': 'a photo blocked by a finger over the lens',
    'dark': 'a completely dark black photo', 'ad': 'an advertisement or coupon', 'logo': 'a logo or clip art',
    'food': 'a photo of food on a plate', 'clothes': 'a photo of clothing or shoes for sale',
    'house': 'a real estate listing photo of a house interior', 'car': 'a damaged car or car dashboard', 'qr': 'a QR code',
    'ceiling': 'an accidental photo of a ceiling', 'book': 'a page of a book or a worksheet',
    'people': 'a photo of people', 'family': 'a family photo of children', 'landscape': 'a landscape photo of nature',
    'pet': 'a photo of a dog or cat', 'event': 'a photo of a party, sports game or performance',
    'kidart': "a child's drawing or school artwork", 'room': 'a photo of a room at home', 'sky': 'a photo of a beach, sky or sunset',
    'baby': 'a baby photo or ultrasound', 'object': 'a photo of an object'}

# Text-embedding helper, run inside the ML container against its own /predict endpoint.
EMB = r'''
import urllib.request,json,uuid,sys
P=json.loads(sys.argv[1]);M=sys.argv[2];out={}
for k,t in P.items():
    b=uuid.uuid4().hex
    body=''.join(f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n' for n,v in [('entries',json.dumps({"clip":{"textual":{"modelName":M,"options":{"language":"en-US"}}}})),('text',t)])+f'--{b}--\r\n'
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:3003/predict',body.encode(),{'Content-Type':f'multipart/form-data; boundary={b}'}),timeout=120))['clip']
    out[k]=r if isinstance(r,str) else json.dumps(r)
print(json.dumps(out))
'''

PHONE = {(1125, 2436), (1179, 2556), (1170, 2532), (1242, 2208), (1320, 2868), (1290, 2796), (1284, 2778), (828, 1792), (750, 1334),
         (640, 1136), (640, 960), (1242, 2688), (1206, 2622), (1194, 2208), (768, 1024), (1536, 2048), (1080, 1920), (1440, 2560),
         (720, 1280), (480, 800)}
GOOD = ['people', 'family', 'landscape', 'pet', 'event', 'room', 'sky', 'baby', 'kidart']
# Which candidate piles went on sheets in the real run (pile number -> categories).
PILES = {1: ['scr_noface'], 2: ['png_other', 'saved_screenshot', 'saved_shop', 'saved_textmsg'], 3: ['saved_meme', 'saved_quote'],
         4: ['saved_map'], 5: ['saved_logo', 'saved_ad', 'saved_flyer', 'blank'], 6: ['scr_faces'], 7: ['gif'],
         8: ['cam_screenshot', 'cam_screenpic'], 9: ['cam_pricetag', 'saved_pricetag', 'cam_label', 'saved_label'],
         10: ['cam_clothes', 'saved_clothes'], 11: ['cam_receipt', 'saved_receipt'], 12: ['cam_book', 'saved_book'], 13: ['black'],
         14: ['blur_bad', 'blur_mid'], 15: ['cam_finger', 'cam_ceiling'], 16: ['cam_food', 'saved_food'], 17: ['cam_car', 'saved_car'],
         18: ['cam_document', 'saved_document'], 19: ['cam_parking', 'saved_parking'], 20: ['v_under2s']}

RULES = """You are sorting one family's photo library (spouse, children, pets, trips). Each image is a numbered sheet: up to 30 small pictures, each with a yellow number at its top left, 6 per row. Look at EVERY picture and give it one verdict.

J = junk, will never be useful or cherished: screenshots of phone screens (apps, home/lock screen, watch face, weather, maps, ads, shopping, social feeds, articles, search results, reservations, routine logistics texts), saved web pictures (decor/hair/nail/clothes/house inspiration, products, stock images, celebrities), memes, quotes, jokes, clip art, logos, patterns, blank or pure black images, movie/cartoon/reaction GIFs, pictures of computer/TV screens, menus, store shelves, price tags, product labels, packaging, clothes or shoes being shopped for, receipts, grocery lists, envelopes, worksheets, book pages, ordinary plates of food or drinks with nobody in them, parking spots, dashboards, traffic, accidental floor/ceiling/finger shots, photos so blurred or dark that nothing can be recognised.
K = keep: anything with real family, friends, kids, teams or pets (also when it is a screenshot of a post, story, video call, or photo of them, or blurry but recognisable, or dark campfire people); trips, scenery, sky, animals, events, concerts, games, weddings; birthday/celebration cakes and home-made special food; kids' art, crafts, handwriting and notes; personal letters, cards, sympathy notes; invitations to family events; heirlooms, jewelry, rings; certificates, diplomas, ID, passport, insurance, tax, legal, contracts, deeds, medical or money documents and screenshots showing account or medical details; property/house plans and plats; own house, its building and its rooms; car accident damage; obituary or memorial; texts that are heartfelt or could be evidence (disputes, threats, legal); school rosters or schedules naming the family's teams.
U = you honestly cannot tell. Use rarely. When torn between J and K, answer K. Never answer J for a picture showing a real personal moment.

Output ONLY one line per sheet, nothing else, in this form (numbers not listed count as K; list all J and U numbers):
s001 n=30 J=1,2,5 U=7
n is the number of pictures on that sheet. If none, write J=- or U=-."""

STRICT = """You are sorting one family's photo library (spouse, children, pets, trips). Each image is a numbered sheet: up to 30 small pictures, each with a yellow number at its top left, 6 per row. Most are screenshots or saved pictures that an earlier, gentler pass kept. The owner now wants a STRICT clean-out: they still see too many screenshots. Look at EVERY picture and give it one verdict.

K = keep only if it shows recognisable real family, friends, kids or pets (including a screenshot of a photo, post or video call showing them), OR it is an important record: ID, passport, certificate, diploma, insurance, tax, legal, medical, bank or money details, contracts, deeds, house plans, accident damage, or a heartfelt personal message or letter.
J = everything else: app screens, social feeds without the family, articles, recipes, shopping, products, decor or hair inspiration, memes, quotes, maps, weather, tickets and reservations already past, routine texts, school worksheets and handouts, blank forms, flyers, menus, receipts, screen photos, random objects, blurry or dark shots with no recognisable person.
U = you honestly cannot tell. Use rarely.

Output ONLY one line per sheet, nothing else, in this form (numbers not listed count as K; list all J and U numbers):
s001 n=30 J=1,2,5 U=7
n is the number of pictures on that sheet. If none, write J=- or U=-."""

TIMELINE = "a.status='active' and a.\"deletedAt\" is null and a.visibility='timeline'"


def cmd_export(a):
    os.makedirs(a.work, exist_ok=True)
    W = lambda n: os.path.join(a.work, n)
    K = f"{C.mine()} and {TIMELINE}"
    rows = C.q(f"select a.id,f.path from asset a join asset_file f on f.\"assetId\"=a.id and f.type='preview' "
               f"and not f.\"isEdited\" where {K} and a.type='IMAGE'")
    open(W("prev_all.txt"), "w").write("".join(f"{i}|{p}\n" for i, p in rows))
    print("photos", len(rows), flush=True)
    model = a.clip_model or C.q("select value->'machineLearning'->'clip'->>'modelName' from system_metadata "
                                "where key='system-config'")[0][0]
    if not model:
        sys.exit("Immich settings do not name a CLIP model; pass --clip-model (Administration > Settings > Machine Learning)")
    dims = C.q("select vector_dims(embedding) from smart_search limit 1")[0][0]
    ml = C.env("IMMICH_ML", "immich_machine_learning")
    vec = json.loads(subprocess.run(["docker", "exec", "-i", ml, "python", "-", json.dumps(PROMPTS), model], input=EMB,
                                    capture_output=True, text=True, check=True).stdout)
    for k, v in vec.items():
        if not re.fullmatch(r"\[[-0-9.eE, ]+\]", v):
            sys.exit(f"unexpected embedding for {k}")
    sql = f"create temp table p(k text,v vector({int(dims)}));\n" + "".join(f"insert into p values('{k}','{v}');\n" for k, v in vec.items())
    sql += (f"select a.id,string_agg(p.k||'='||round((1-(s.embedding<=>p.v))::numeric,4),',') from asset a "
            f"join smart_search s on s.\"assetId\"=a.id cross join p where {K} group by 1;")
    open(W("sim.txt"), "w").write(C.q_raw(sql))
    meta = (f'copy (select a.id,a.type,a."originalFileName",a."isFavorite",a."livePhotoVideoId" is not null,coalesce(a.duration::text,\'0\'),'
            f'e.make,e.model,a.width,a.height,e."fileSizeInByte",a."localDateTime"::date,e.latitude is not null,'
            f'(select count(*) from asset_face x where x."assetId"=a.id and x."deletedAt" is null),'
            f'(select count(*) from album_asset x where x."albumId" is not null and x."assetId"=a.id),'
            f'(select left(text,400) from ocr_search o where o."assetId"=a.id),e.description '
            f'from asset a join asset_exif e on e."assetId"=a.id where {K}) to stdout csv;')
    open(W("meta.csv"), "w").write(C.q_raw(meta))
    C.run_in_ml("junk.py", ["_blur"], a.work, cpus="5")
    print("wrote meta.csv, sim.txt, blur.txt in", a.work)


def _blur():
    """Inside the ML image: sharpness (95th percentile and median of 8x8 block Laplacian variance),
    mean, spread and 99th-percentile brightness of each preview."""
    import cv2
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(1)

    def f(l):
        i, p = l.strip().split("|", 1)
        try:
            g = cv2.imread(p, 0)
            if g is None:
                return f"{i}|ERR"
            s = 1024 / max(g.shape)
            g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else g
            L = cv2.Laplacian(cv2.GaussianBlur(g, (3, 3), 0), cv2.CV_32F); h, w = g.shape
            t = [L[y * h // 8:(y + 1) * h // 8, x * w // 8:(x + 1) * w // 8].var() for y in range(8) for x in range(8)]
            return f"{i}|{np.percentile(t, 95):.1f}|{np.median(t):.1f}|{g.mean():.1f}|{g.std():.1f}|{np.percentile(g, 99):.0f}"
        except Exception:
            return f"{i}|ERR"
    with ThreadPoolExecutor(5) as ex, open("/w/blur.txt", "w") as out:
        for r in ex.map(f, open("/w/prev_all.txt").read().splitlines()):
            out.write(r + "\n")


def load(work):
    W = lambda n: os.path.join(work, n)
    M = list(csv.reader(open(W("meta.csv"))))
    B = {l.split("|")[0]: l.strip().split("|")[1:] for l in open(W("blur.txt"))}
    S = {}
    for l in open(W("sim.txt")):
        i, s = l.rstrip("\n").split("\t")
        S[i] = {k: float(v) for k, v in (x.split("=") for x in s.split(","))}
    return M, B, S


def category(r, B, S):
    """The proven rules. Returns a pile name or None (= not a candidate)."""
    i, t, fn, fav, live, dur, mk, mo, w, h, sz, d, gps, fc, alb, ocr, desc = r
    fc = int(fc); w = int(w or 0); h = int(h or 0); dur = C.ms(dur); ext = fn.lower().rsplit(".", 1)[-1]; s = S.get(i, {})
    b = B.get(i); sharp = float(b[0]) if b and b[0] != "ERR" else None
    cam = bool(mk)
    if fav == "t" or int(alb) > 0:
        return "skip_fav_album"
    if t == "VIDEO":
        if dur and dur < 2000: return "v_under2s"
        if not cam and ("screenrec" in fn.lower() or fn.startswith("RPReplay") or (min(w, h), max(w, h)) in
                        {(886, 1920), (884, 1920), (828, 1792), (1170, 2532), (1180, 2556), (1126, 2436)}): return "v_screenrec"
        if not cam and dur < 15000 and max(w, h) <= 1000: return "v_small_saved"
        return None
    if not s:
        return None
    top = max(s, key=s.get)
    if ext == "gif": return "gif"
    if b and b[0] != "ERR" and float(b[3]) < 14 and float(b[4]) < 60 and fc == 0: return "black"
    if b and b[0] != "ERR" and float(b[3]) < 10 and fc == 0: return "blank"
    scr = (not cam and ((min(w, h), max(w, h)) in PHONE and ext == "png")) or "screenshot" in fn.lower()
    if scr:
        return "scr_faces" if fc else "scr_noface"
    if fc == 0 and not cam and top in ("meme", "quote", "logo", "ad", "flyer"): return "saved_" + top
    if fc == 0 and top in ("receipt", "document", "qr", "label", "pricetag", "parking", "screenpic", "whiteboard", "book", "screenshot",
                           "textmsg", "shop", "map", "car", "clothes", "food", "house", "flyer", "ad", "finger", "dark", "ceiling", "pocket"):
        return ("cam_" if cam else "saved_") + top
    if sharp is not None and sharp < 12 and fc == 0: return "blur_bad"
    if sharp is not None and sharp < 25 and fc == 0: return "blur_mid"
    if sharp is not None and sharp < 15: return "blur_faces"
    if fc == 0 and not cam and max(w, h) <= 500: return "tiny"
    if not cam and max(w, h) <= 500: return "tiny_faces"
    if not cam and re.match(r"^(FullSizeRender|Attach|incoming|image|received_|FB_IMG|IMG_\d+_\d+_\d+|Messenger|signal|WA|Snapchat|S\d)", fn, re.I):
        return "saved_msgs"
    if fc == 0 and not cam and ext == "png": return "png_other"
    return None


def cmd_classify(a):
    M, B, S = load(a.work)
    cats = collections.defaultdict(list)
    for r in M:
        c = category(r, B, S)
        if c:
            cats[c].append(r)
    for c, v in sorted(cats.items(), key=lambda x: -len(x[1])):
        print(f"{c:18}{len(v):6}{sum(int(r[10] or 0) for r in v) / 1e6:9.0f} MB", "(on sheets)" if any(c in p for p in PILES.values()) else "")
    json.dump({c: [r[0] for r in v] for c, v in cats.items()}, open(os.path.join(a.work, "cats.json"), "w"))


def cmd_plan(a):
    M = {r[0]: r for r in csv.reader(open(os.path.join(a.work, "meta.csv")))}
    os.makedirs(a.sheets, exist_ok=True)
    if a.ids:
        groups = {0: json.load(open(a.ids))}
    else:
        cats = json.load(open(os.path.join(a.work, "cats.json")))
        groups = {g: [i for c in cs for i in cats.get(c, [])] for g, cs in PILES.items()}
    out, n = {}, 0
    for g, ids in groups.items():
        ids = sorted((i for i in ids if i in M), key=lambda i: M[i][11] + M[i][2])
        for k in range(0, len(ids), 30):
            n += 1; out[f"{a.prefix}{n:03d}"] = {"g": g, "ids": ids[k:k + 30]}
    json.dump(out, open(os.path.join(a.sheets, "sheets.json"), "w"))
    allids = [i for v in out.values() for i in v["ids"]]
    prev = []
    for k in range(0, len(allids), 5000):
        prev += C.q(f"select \"assetId\",path from asset_file where type='preview' and not \"isEdited\" "
                    f"and \"assetId\" in ({C.ids_sql(allids[k:k + 5000])})")
    open(os.path.join(a.sheets, "prev.txt"), "w").write("".join(f"{i}|{p}\n" for i, p in prev))
    print("sheets", n, "pictures", len(allids), "| next: sheets.py numbered --work", a.sheets)


def cmd_nocam(a):
    seen = set()
    for d in a.seen:
        seen |= {i for v in json.load(open(os.path.join(d, "sheets.json"))).values() for i in v["ids"]}
    rows = C.q(f'select a.id from asset a left join asset_exif e on e."assetId"=a.id where {C.mine()} and {TIMELINE} '
               f'and a.type=\'IMAGE\' and coalesce(e.make,\'\')=\'\' and not a."isFavorite" '
               f'and not exists(select 1 from album_asset x where x."assetId"=a.id)')
    ids = [r[0] for r in rows if r[0] not in seen]
    json.dump(ids, open(a.out, "w"))
    print("no-camera photos not yet shown", len(ids), "->", a.out)


def cmd_verdicts(a):
    S = json.load(open(os.path.join(a.sheets, "sheets.json")))
    pat = re.compile(r"^([a-z]\d{3}) n=(\d+) J=([\d,\- ]*?)(?: U=([\d,\- ]*?))?\s*$", re.M)
    nums = lambda s: {int(x) for x in re.findall(r"\d+", s or "")}

    def load_dir(d):
        o = {}
        for f in glob.glob(os.path.join(d, "*.txt")):
            for n, c, j, u in pat.findall(open(f).read()):
                if n not in S:
                    continue
                if int(c) != len(S[n]["ids"]):
                    print("count mismatch, ignored", f, n, c); continue
                o.setdefault(n, {k: ("J" if k in nums(j) else "U" if k in nums(u) else "K") for k in range(1, len(S[n]["ids"]) + 1)})
        return o
    A, B2 = load_dir(a.j1), load_dir(a.j2)
    cnt = collections.Counter(); T, H = [], []
    for n in S:
        for k, i in enumerate(S[n]["ids"], 1):
            x = A.get(n, {}).get(k, "-"); y = B2.get(n, {}).get(k, "-"); cnt[x + y] += 1
            if x == "J" and y == "J":
                T.append(["junk", n, k, i, "both-judges"])
            elif "J" in x + y or "U" in x + y:
                H.append([n, k, i, x + y])
    print("sheets", len(S), "judge1", len(A), "judge2", len(B2), dict(cnt.most_common()), "trash", len(T), "disputed", len(H))
    json.dump(T, open(a.out, "w")); json.dump(H, open(a.disputed, "w"))


def main():
    if sys.argv[1:2] == ["_blur"]:
        return _blur()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("export"); p.add_argument("--work", required=True); p.add_argument("--clip-model")
    p = sp.add_parser("classify"); p.add_argument("--work", required=True)
    p = sp.add_parser("plan"); p.add_argument("--work", required=True); p.add_argument("--sheets", required=True)
    p.add_argument("--ids"); p.add_argument("--prefix", default="s")
    p = sp.add_parser("nocam"); p.add_argument("--work", required=True); p.add_argument("--seen", action="append", default=[])
    p.add_argument("--out", required=True)
    p = sp.add_parser("rules"); p.add_argument("--strict", action="store_true")
    p = sp.add_parser("verdicts"); p.add_argument("--sheets", required=True); p.add_argument("--j1", required=True)
    p.add_argument("--j2", required=True); p.add_argument("--out", required=True); p.add_argument("--disputed", required=True)
    a = ap.parse_args()
    if a.cmd == "rules":
        return print(STRICT if a.strict else RULES)
    {"export": cmd_export, "classify": cmd_classify, "plan": cmd_plan, "nocam": cmd_nocam, "verdicts": cmd_verdicts}[a.cmd](a)


if __name__ == "__main__":
    main()
