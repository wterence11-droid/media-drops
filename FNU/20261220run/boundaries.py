#!/usr/bin/env python3
"""Compute per-card audio boundaries for each take.
Primary: align STT word timestamps (difflib) to card scripts.
Fallback (truncated tail of LF main take): N longest silence gaps in the region.
Writes boundaries/<take>.json: list of [start, end] per card in take order."""
import json, os, re, subprocess, difflib

ROOT = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(ROOT, "SCRIPTS_FINAL.json")))
os.makedirs(os.path.join(ROOT, "boundaries"), exist_ok=True)

def toks(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace(".", " ").replace("-", " "))

def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip())

def all_gaps(mp3, d=0.25):
    p = subprocess.run(["ffmpeg", "-i", mp3, "-af", f"silencedetect=noise=-38dB:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", p.stderr)]
    en = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", p.stderr)]
    return list(zip(st, en[:len(st)]))

def word_boundaries(words, card_token_lists):
    """words: list of {text,start,end}. Returns list of (first_word_idx,last_word_idx) per card,
    or None where the card is beyond the word list."""
    wt = []
    wmap = []  # token idx -> word idx
    for i, w in enumerate(words):
        for t in toks(w.get("text") or w.get("word") or ""):
            wt.append(t); wmap.append(i)
    st = []
    smap = []  # token idx -> card idx
    for ci, ctoks in enumerate(card_token_lists):
        for t in ctoks:
            st.append(t); smap.append(ci)
    sm = difflib.SequenceMatcher(None, st, wt, autojunk=False)
    # map script token -> transcript token for matched blocks
    s2w = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            s2w[a + k] = b + k
    out = []
    for ci in range(len(card_token_lists)):
        idxs = [i for i in range(len(st)) if smap[i] == ci and i in s2w]
        if not idxs:
            out.append(None); continue
        wi_first = wmap[s2w[min(idxs)]]
        wi_last = wmap[s2w[max(idxs)]]
        # coverage check: at least 60% of card tokens matched
        total = sum(1 for i in range(len(st)) if smap[i] == ci)
        if len(idxs) / total < 0.6:
            out.append(None); continue
        out.append((float(words[wi_first]["start"]), float(words[wi_last]["end"])))
    return out

def finalize(spans, total):
    """spans: list of (first_word_start,last_word_end) or None -> hard [start,end) boundaries."""
    n = len(spans)
    bounds = []
    for k in range(n):
        if spans[k] is None:
            return None
    pts = [0.0]
    for k in range(n - 1):
        pts.append((spans[k][1] + spans[k + 1][0]) / 2)
    pts.append(total)
    return [[pts[i], pts[i + 1]] for i in range(n)]

def gaps_in_region(mp3, lo, hi, n_needed):
    g = [x for x in all_gaps(mp3) if x[0] > lo + 0.2 and x[1] < hi - 0.2]
    g.sort(key=lambda x: x[1] - x[0], reverse=True)
    pick = sorted(g[:n_needed], key=lambda x: x[0])
    return [(a + b) / 2 for a, b in pick] if len(pick) == n_needed else None

results = {}
for asset in S["assets"]:
    aid = asset["id"]
    if "splice" in asset:
        sp = asset["splice"]; a, e, b = sp["partA_cards"], sp["ext_cards"], sp["partB_cards"]
        main_cards = asset["cards"][:a] + asset["cards"][a + e:]
        ext_cards = asset["cards"][a:a + e]
        jobs = [(f"{aid}", main_cards, os.path.join(ROOT, "audio", f"{aid}.mp3"), os.path.join(ROOT, "transcripts", f"{aid}.json")),
                (f"{aid}-EXT", ext_cards, os.path.join(ROOT, "audio", f"{aid}-EXT.mp3"), os.path.join(ROOT, "transcripts", f"{aid}-EXT.json"))]
    else:
        jobs = [(aid, asset["cards"], os.path.join(ROOT, "audio", f"{aid}.mp3"), os.path.join(ROOT, "transcripts", f"{aid}.json"))]
    for take, cards, mp3, tpath in jobs:
        tr = json.load(open(tpath))
        total = duration(mp3)
        ctoks = [toks(c["narration"]) for c in cards]
        spans = word_boundaries(tr["words"], ctoks)
        covered = [i for i, s in enumerate(spans) if s is not None]
        b = finalize(spans, total)
        if b is None:
            # hybrid: words cover a prefix; silence gaps for the rest
            k = 0
            while k < len(spans) and spans[k] is not None:
                k += 1
            if k < 2:
                raise SystemExit(f"{take}: alignment failed early (covered {covered})")
            pts = [0.0]
            for i in range(k - 1):
                pts.append((spans[i][1] + spans[i + 1][0]) / 2)
            lo = spans[k - 1][1]  # last covered card's final word end
            rem = len(spans) - k  # cards remaining
            cuts = gaps_in_region(mp3, lo, total, rem)
            if cuts is None:
                raise SystemExit(f"{take}: gap fallback failed for {rem} cards after {lo:.1f}s")
            pts += cuts + [total]
            b = [[pts[i], pts[i + 1]] for i in range(len(spans))]
            print(f"{take}: words for first {k} cards, {rem} by longest-gap")
        else:
            print(f"{take}: all {len(spans)} cards word-aligned")
        json.dump(b, open(os.path.join(ROOT, "boundaries", f"{take}.json"), "w"))
        # sanity: monotonic, min 1.5s
        for i, (s0, s1) in enumerate(b):
            assert s1 - s0 > 1.5, (take, i, s0, s1)
print("ok")
