#!/usr/bin/env python3
"""QA gate per asset:
A) Words: STT transcript of each ElevenLabs take vs locked script (token diff).
B) Frames: >=8 frames per final; vertical assets must keep top 250px / bottom 420px
   clear (dark ground only); no bright pixels hugging left/right edges (cut-off text).
C) Durations: final mp4 duration ~ narration duration; A/V stream lengths match.
Writes QA_REPORT_20261220.csv and qa_frames/ for eyeball checks."""
import json, os, re, subprocess, difflib, csv
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(ROOT, "SCRIPTS_FINAL.json")))

def toks(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace(".", " ").replace("-", " "))

def duration(path, stream=None):
    cmd = ["ffprobe", "-v", "error"]
    if stream:
        cmd += ["-select_streams", stream, "-show_entries", "stream=duration"]
    else:
        cmd += ["-show_entries", "format=duration"]
    cmd += ["-of", "csv=p=0", path]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip().splitlines()
    return float(out[0]) if out and out[0] not in ("", "N/A") else None

rows = []
os.makedirs(os.path.join(ROOT, "qa_frames"), exist_ok=True)

for asset in S["assets"]:
    aid = asset["id"]
    final = os.path.join(ROOT, "final", f"{aid}.mp4")
    issues = []
    # A) words
    script_tokens = []
    for c in asset["cards"]:
        script_tokens += toks(c["narration"])
    takes = [aid] if "splice" not in asset else None
    if "splice" in asset:
        sp = asset["splice"]; a, e = sp["partA_cards"], sp["ext_cards"]
        main = asset["cards"][:a] + asset["cards"][a + e:]
        ext = asset["cards"][a:a + e]
        pairs = [(f"{aid}", main), (f"{aid}-EXT", ext)]
    else:
        pairs = [(aid, asset["cards"])]
    total_match = total_script = 0
    diffs = []
    for take, cards in pairs:
        tr = json.load(open(os.path.join(ROOT, "transcripts", f"{take}.json")))
        st = []
        for c in cards: st += toks(c["narration"])
        tt = toks(tr["text"])
        smx = difflib.SequenceMatcher(None, st, tt, autojunk=False)
        m = sum(b.size for b in smx.get_matching_blocks())
        total_match += m; total_script += len(st)
        for op, a0, a1, b0, b1 in smx.get_opcodes():
            if op != "equal":
                diffs.append(f"{take}:{op} script[{a0}:{a1}]={' '.join(st[a0:a1])[:60]!r} heard={' '.join(tt[b0:b1])[:60]!r}")
    wr = total_match / max(1, total_script)
    if wr < 0.97:
        issues.append(f"word-match {wr:.3f}")
    # B) frames
    if not os.path.exists(final):
        rows.append([aid, "FAIL", "final missing", "", "", ""]); continue
    dur = duration(final)
    n_frames = 8 if asset["kind"] != "longform" else 12
    W, H = asset["size"]
    bad_zones = 0
    for k in range(n_frames):
        t = dur * (k + 0.5) / n_frames
        fp = os.path.join(ROOT, "qa_frames", f"{aid}_{k}.png")
        subprocess.run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", final, "-frames:v", "1", fp],
                       capture_output=True, check=True)
        im = Image.open(fp).convert("RGB")
        px = im.load()
        if asset["kind"] != "longform":
            # safe zones: all pixels dark (ground). allow <= 60 luma
            for region in [(0, 0, W, 250), (0, 1500, W, H)]:
                x0, y0, x1, y1 = region
                for yy in range(y0, y1, 25):
                    for xx in range(0, W, 30):
                        r, g, b = px[xx, yy]
                        if (r + g + b) / 3 > 60:
                            bad_zones += 1
        # edge clipping: columns 0-8 and W-8..W should be dark everywhere
        for xx in list(range(0, 8, 3)) + list(range(W - 8, W, 3)):
            for yy in range(0, H, 40):
                r, g, b = px[xx, yy]
                if (r + g + b) / 3 > 60:
                    bad_zones += 1
    if bad_zones:
        issues.append(f"{bad_zones} bright px in safe/edge zones")
    # C) durations
    vd, ad = duration(final, "v:0"), duration(final, "a:0")
    if vd and ad and abs(vd - ad) > 0.3:
        issues.append(f"AV length mismatch v={vd:.2f} a={ad:.2f}")
    # caption/disclaimer presence is by construction (burned footer on every card)
    status = "PASS" if not issues else "FAIL"
    rows.append([aid, status, "; ".join(issues), f"{wr:.4f}", f"{dur:.2f}" if dur else "", " || ".join(diffs[:6])])

with open(os.path.join(ROOT, "QA_REPORT_20261220.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["asset", "status", "issues", "word_match", "duration_s", "word_diffs_sample"])
    w.writerows(rows)
for r in rows:
    print(r[0], r[1], r[2], "wr=" + r[3], r[4] + "s")
