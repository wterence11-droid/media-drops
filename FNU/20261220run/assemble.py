#!/usr/bin/env python3
"""Assemble FNU videos: per-card still segments (subtle zoom) timed to narration
card boundaries found at the inserted 1.4s breaks, concat, mux with loudness-
normalized audio. LF01 splices the extension take (cards 13-17) into the main take."""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = json.load(open(os.path.join(ROOT, "SCRIPTS_FINAL.json")))
FPS = 30

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)

def silences(wav, dur):
    p = subprocess.run(["ffmpeg", "-i", wav, "-af", f"silencedetect=noise=-38dB:d={dur}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", p.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", p.stderr)]
    return list(zip(starts, ends[:len(starts)]))

def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip())

def boundaries(wav, n_cards):
    total = duration(wav)
    best = None
    for dur in (1.15, 1.05, 0.95, 0.85, 0.75, 0.65):
        gaps = [g for g in silences(wav, dur) if g[0] > 0.3 and g[1] < total - 0.3]
        if len(gaps) == n_cards - 1:
            cuts = [(a + b) / 2 for a, b in gaps]
            pts = [0.0] + cuts + [total]
            return [(pts[i], pts[i + 1]) for i in range(n_cards)], dur
        best = (dur, len(gaps))
    raise RuntimeError(f"{wav}: wanted {n_cards-1} gaps, last try {best}")

def make_segment(png, seconds, size, out):
    W, H = size
    frames = max(2, round(seconds * FPS))
    vf = (f"scale={W*2}:{H*2}:flags=lanczos,"
          f"zoompan=z='1+0.00006*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:fps={FPS}:s={W}x{H},"
          f"format=yuv420p")
    run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-vf", vf, "-frames:v", str(frames),
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", out])
    return frames

def assemble(asset):
    aid = asset["id"]
    size = asset["size"]
    adir = os.path.join(ROOT, "cards", aid)
    wdir = os.path.join(ROOT, "work", aid)
    os.makedirs(wdir, exist_ok=True)
    n = len(asset["cards"])
    main_mp3 = os.path.join(ROOT, "audio", f"{aid}.mp3")
    if "splice" in asset:
        sp = asset["splice"]
        ext_mp3 = os.path.join(ROOT, "audio", f"{aid}-EXT.mp3")
        a, e, b = sp["partA_cards"], sp["ext_cards"], sp["partB_cards"]
        parts = [(main_mp3, a + b, list(range(0, a)) + list(range(a + e, n))),
                 (ext_mp3, e, list(range(a, a + e)))]
    else:
        parts = [(main_mp3, n, list(range(n)))]
    seg_by_card = {}
    for p_i, (mp3, ncards, cardmap) in enumerate(parts):
        wav = os.path.join(wdir, f"part{p_i}.wav")
        run(["ffmpeg", "-y", "-i", mp3, "-ar", "48000", "-ac", "2", wav])
        take = os.path.splitext(os.path.basename(mp3))[0]
        bnds = json.load(open(os.path.join(ROOT, "boundaries", f"{take}.json")))
        assert len(bnds) == ncards, (take, len(bnds), ncards)
        print(f"  {os.path.basename(mp3)}: {ncards} segs from word-aligned boundaries")
        for k, (s, en) in enumerate(bnds):
            seg_by_card[cardmap[k]] = (wav, s, en)
    assert len(seg_by_card) == n
    fv = open(os.path.join(wdir, "concat_v.txt"), "w")
    fa = open(os.path.join(wdir, "concat_a.txt"), "w")
    for i in range(n):
        wav, s, en = seg_by_card[i]
        aw = os.path.join(wdir, f"a{i:02d}.wav")
        run(["ffmpeg", "-y", "-i", wav, "-ss", f"{s:.4f}", "-to", f"{en:.4f}", aw])
        alen = duration(aw)
        frames = make_segment(os.path.join(adir, f"c{i:02d}.png"), alen, size, os.path.join(wdir, f"v{i:02d}.mp4"))
        target = frames / FPS
        aw2 = os.path.join(wdir, f"ap{i:02d}.wav")
        run(["ffmpeg", "-y", "-i", aw, "-af", f"apad=whole_dur={target:.6f}", "-t", f"{target:.6f}", aw2])
        fv.write(f"file 'v{i:02d}.mp4'\n")
        fa.write(f"file 'ap{i:02d}.wav'\n")
    fv.close(); fa.close()
    vall = os.path.join(wdir, "video_all.mp4")
    aall = os.path.join(wdir, "audio_all.wav")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat_v.txt", "-c", "copy", vall], cwd=wdir)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat_a.txt", aall], cwd=wdir)
    anorm = os.path.join(wdir, "audio_norm.wav")
    run(["ffmpeg", "-y", "-i", aall, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", anorm])
    os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
    out = os.path.join(ROOT, "final", f"{aid}.mp4")
    run(["ffmpeg", "-y", "-i", vall, "-i", anorm, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out])
    print(f"  -> {out} {duration(out):.2f}s")

if __name__ == "__main__":
    only = set(sys.argv[1:]) or None
    for asset in SCRIPTS["assets"]:
        if only and asset["id"] not in only: continue
        print(asset["id"])
        assemble(asset)
