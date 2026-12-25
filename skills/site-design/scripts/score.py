#!/usr/bin/env python3
"""Score screens out of 10: two AIs (Codex and Claude), each asked twice with the pictures in a different order.

  score.py "<what the screen is for>" today=/full/today.png new=/full/new.png [more=...]

Names are hidden from the judges. Same size and same content in every picture, or the numbers do not compare.
Treat a gap under 0.5 as a tie. The score ranks versions; the owner's pick decides.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LINES = {
    "Separation": "can you tell at a glance where one topic ends and the next begins?",
    "Brightness": "comfortable for an hour, neither gloomy nor glaring?",
    "Order": "does the eye know what to look at first, and what still needs doing?",
    "Calm": "little clutter, one colour family, no big summary, nothing repeated?",
    "Neatness": "alignment, spacing and sizes consistent?",
    "Reading": "text easy to read, and each value easy to match to its label?",
    "Appeal": "pleasant to look at?",
}
if len(sys.argv) < 3 or not all("=" in a for a in sys.argv[2:]):
    sys.exit(__doc__)
use, shots = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
for _, p in shots:
    if not Path(p).is_file(): sys.exit(f"Picture not found: {p}")
ask = Path(__file__).resolve().parents[2] / "build/scripts/other_ai.py"
if not ask.is_file(): ask = Path.home() / ".claude/skills/build/scripts/other_ai.py"
tmp = Path(tempfile.mkdtemp(prefix="score-"))
for i, (_, p) in enumerate(shots):  # neutral file names, because a judge can see them
    subprocess.run(["sips", "-Z", "1800", p, "--out", str(tmp / f"x{i}.png")], check=True, capture_output=True)
n = len(shots)
(tmp / "q.md").write_text(f"""{n} versions of one screen, in picture order S1 to S{n}. Used for: {use}
Judge only what you see. You are not told which is old or new. Score each 0 to 10 on each line
(5 = ordinary business software, 9 = as good as Linear or Stripe). Use the whole range:
""" + "\n".join(f"{i} {k}: {v}" for i, (k, v) in enumerate(LINES.items(), 1)) + f"""
Give one line per screen, exactly like "S1: 5 5 5 5 5 5 5". Then one line per screen like
"S1 fault: ..." with its worst fault and the exact place, under 20 words.""")

def judge(job):
    ai, order = job
    cmd = [sys.executable, str(ask), ai, str(tmp / "q.md"), "--minutes", "4"]
    for i in order: cmd += ["--image", str(tmp / f"x{i}.png")]
    out = subprocess.run(cmd, capture_output=True, text=True)
    got = {int(s) - 1: [int(x) for x in v.split()] for s, v in re.findall(r"^\W*S(\d+)\W*:\W*((?:\d+ +){6}\d+)\W*$", out.stdout, re.M)}
    if out.returncode or set(got) != set(range(n)): return ai, None, (out.stdout + out.stderr)[-300:]
    faults = {int(s) - 1: t for s, t in re.findall(r"S(\d+) fault\W*:?\W*(.+)", out.stdout)}
    return ai, {order[s]: v for s, v in got.items()}, {order[s]: t for s, t in faults.items() if s < n}

fwd = list(range(n)); jobs = [(ai, o) for ai in ("codex", "claude") for o in (fwd, fwd[::-1])]
with ThreadPoolExecutor(4) as pool: results = list(pool.map(judge, jobs))
good = [r for r in results if r[1]]
for ai, ok, why in results:
    if not ok: print(f"NO SCORE from {ai}: {why}")
if not good: sys.exit("Nothing was scored.")
if len({r[0] for r in good}) < 2: print("Only one AI answered, so treat this as a rough guess.")
mean = lambda xs: sum(xs) / len(xs)
print(f"{'':12}" + "".join(f"{name:>10}" for name, _ in shots))
for li, k in enumerate(LINES): print(f"{k:12}" + "".join(f"{mean([r[1][i][li] for r in good]):10.1f}" for i in fwd))
print(f"{'TOTAL':12}" + "".join(f"{mean([mean(r[1][i]) for r in good]):10.1f}" for i in fwd))
print(f"{'range':12}" + "".join(f"{min(mean(r[1][i]) for r in good):6.1f}-{max(mean(r[1][i]) for r in good):.1f}" for i in fwd))
for i, (name, _) in enumerate(shots):
    for ai, _, f in good: print(f"{name} | {ai}: {f.get(i, 'no fault given')}")
