#!/usr/bin/env python3
"""sheets.py - draw contact sheets for a model (or a person) to judge. Read-only on the library.

  sheets.py numbered --work DIR
      For junk sorting. DIR/sheets.json is {"s001": {"ids": [...up to 30]}, ...}; DIR/prev.txt has
      "asset_id|preview path" lines. Draws DIR/full/s001.jpg: 30 tiles, 6 per row, each with a yellow
      number 1-30 at its top left. Pair with junk.py (it writes both files).
  sheets.py groups --work DIR
      For look-alike picking. DIR/sheets.json is {"n001": [[ids of group 1], [ids of group 2], ...]}.
      Each picture gets a frame and a label "G3-2" (group 3, photo 2) in its group's colour, up to 30
      tiles, 6 per row. Pair with near.py (it writes both files).
Both run inside the Immich ML image (it has OpenCV); the script starts that container itself.
Needs IMMICH_LIBRARY (see common.py). Sheet images are written to DIR/full/.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, H = 256, 276  # tile size used in the real run; 6 tiles per row
GROUP_COLOURS = [(0, 255, 255), (255, 160, 0), (80, 255, 80), (255, 80, 255), (80, 160, 255)]


def _draw(kind):
    import cv2
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor  # OpenCV releases the GIL while decoding and resizing
    P = dict(l.rstrip("\n").split("|", 1) for l in open("/w/prev.txt"))
    S = json.load(open("/w/sheets.json"))
    os.makedirs("/w/full", exist_ok=True)

    def tile(i, label, col, frame):
        t = np.full((H, W, 3), 45, np.uint8)
        im = cv2.imread(P[i]) if i in P else None
        if im is not None:
            s = min((W - 6) / im.shape[1], (H - 30) / im.shape[0])
            im = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
            t[26:26 + im.shape[0], 3:3 + im.shape[1]] = im
        if frame:
            cv2.rectangle(t, (0, 0), (W - 1, H - 1), col, 3)
        cv2.putText(t, label, (6 if frame else 4, 21), cv2.FONT_HERSHEY_SIMPLEX, .75, col, 2)
        return t, im is None

    def mk(item):
        n, v = item; ts = []; miss = 0
        if kind == "numbered":
            for j, i in enumerate(v["ids"], 1):
                t, m = tile(i, str(j), (0, 255, 255), False); ts.append(t); miss += m
        else:
            for gi, g in enumerate(v, 1):
                col = GROUP_COLOURS[gi % 5]
                for j, i in enumerate(g, 1):
                    t, m = tile(i, f"G{gi}-{j}", col, True); ts.append(t); miss += m
        while len(ts) % 6:
            ts.append(np.zeros((H, W, 3), np.uint8))
        cv2.imwrite(f"/w/full/{n}.jpg", np.vstack([np.hstack(ts[k:k + 6]) for k in range(0, len(ts), 6)]), [1, 82])
        return miss

    with ThreadPoolExecutor(4) as e:
        print("sheets", len(S), "pictures that would not open", sum(e.map(mk, S.items())))


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("numbered", "groups", "_numbered", "_groups"):
        sys.exit(__doc__)
    if sys.argv[1].startswith("_"):
        return _draw(sys.argv[1][1:])
    if sys.argv[2:3] != ["--work"] or len(sys.argv) < 4:
        sys.exit("usage: sheets.py numbered|groups --work DIR")
    import common as C
    C.run_in_ml("sheets.py", ["_" + sys.argv[1]], sys.argv[3])


if __name__ == "__main__":
    main()
