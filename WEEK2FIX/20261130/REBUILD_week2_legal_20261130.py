# Week-2 legal-wording rebuild (ARCHITECT, Mon Nov 30 2026). DOT words HOLD 20261129T2348Z.
# Rebuilds WK-1201 and WTCD-1202 with DOT's exact replacement card words. All cards are re-rendered in the brand look.
# Voice: unchanged lines are cut from the booked finals (hash-checked); changed lines are new takes in the same brand voice (eleven_v4, one take each).
import json, subprocess, hashlib, os, sys
import numpy as np, soundfile as sf, librosa
from PIL import Image, ImageDraw, ImageFont
ROOT = "/home/claude/legalfix"; IN, OUT, TMP, CARDS = (f"{ROOT}/{d}" for d in ("in", "out", "tmp", "cards"))
W, H, SR, FPS = 1080, 1920, 48000, 30
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
JOBS = {
 "WK-1201": dict(src="WK-1201-final.mp4", src_sha="765baa846d5df15b5ee1cec1a2aaa5345ef531f6c91f5b26789086b2f0983d3a", label="WELL KEPT",
   top=(13, 42, 28), low=(28, 64, 47), foot=(5, 22, 14), accent=(240, 232, 214), body=(244, 244, 240),
   foot1="Source: 755 ILCS 27 (Illinois Transfer on Death Instrument Act)", foot2="General info, not legal advice. Laws vary by state. AI voice and visuals.",
   title="The deed that only works after you're gone", lufs=-16,
   cards=[("In Illinois, there is a deed that does nothing while you're alive.", ("keep", 1.002, 5.220)),
          ("It's called a transfer on death instrument. Sign with at least two witnesses and a notary, then record it in the county where the home is located before you die.", ("new", "wk_c3.mp3")),
          ("You can change your mind at any time. It is revocable.", ("keep", 12.408, 15.557)),
          ("When you pass, the home goes to the person you named, without a probate case for that house.", ("keep", 16.098, 21.025)),
          ("Afterward, the beneficiary can record a notice of death affidavit to confirm title.", ("new", "wk_c6.mp3"))]),
 "WTCD-1202": dict(src="WTCD-1202-final.mp4", src_sha="193c8a5599018e0b4edb34dbd084740730bf42481e7c70bdccbf82eb3ea3d32f", label="WHAT THEY CAN'T DO",
   top=(14, 46, 45), low=(20, 63, 63), foot=(4, 21, 23), accent=(240, 200, 110), body=(244, 244, 240),
   foot1="Source: CFPB - consumerfinance.gov", foot2="Not legal advice. Laws vary by state. AI voice and visuals.",
   title="Can a debt collector tell your boss?", lufs=-16,
   cards=[("Can a debt collector tell your boss about your debt?", ("keep", 1.006, 3.828)),
          ("Generally, no. A collector can ask your employer how to reach you.", ("new", "wtcd_c3.mp3")),
          ("They can't disclose your debt when doing that. Narrow exceptions apply, such as your prior permission given directly to the collector or a court's permission.", ("new", "wtcd_c4.mp3")),
          ("If the collector knows or should know your employer bans these calls, they generally can't call you at work.", ("new", "wtcd_c5.mp3")),
          ("Know the rule before the phone rings.", ("keep", 16.907, 19.125))]),
}
def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for wd in text.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur); return lines
def card(j, text, idx, n, title=False):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); band = 1612
    for y in range(band):
        t = y / band; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(j["top"], j["low"])))
    d.rectangle([0, band, W, H], fill=j["foot"])
    f = ImageFont.truetype(SANSB, 40); w = d.textlength(j["label"], font=f)
    d.rectangle([(W - w) / 2 - 28, 266, (W + w) / 2 + 28, 336], outline=j["accent"], width=3)
    d.text(((W - w) / 2, 277), j["label"], font=f, fill=j["accent"])
    if title: f = ImageFont.truetype(SERIFB, 86); gap = 108; col = j["accent"]
    else:
        size = 62 if len(text) < 110 else 56
        f = ImageFont.truetype(SANS, size); gap = int(size * 1.3); col = j["body"]
    lines = wrap(d, text, f, 900); y = 860 - (len(lines) * gap) // 2
    for ln in lines:
        w = d.textlength(ln, font=f); d.text(((W - w) / 2, y), ln, font=f, fill=col); y += gap
    d.rectangle([W / 2 - 92, y + 22, W / 2 + 92, y + 30], fill=j["accent"])
    x0 = W / 2 - (n - 1) * 22.5
    for i in range(n):
        r = 9 if i == idx else 5; c = j["accent"] if i == idx else tuple(int(a * 0.55 + b * 0.45) for a, b in zip(j["accent"], j["low"]))
        d.ellipse([x0 + i * 45 - r, 1540 - r, x0 + i * 45 + r, 1540 + r], fill=c)
    for txt, font, size, yy, c in ((j["foot1"], SANS, 30, 1650, (244, 244, 240)), (j["foot2"], SANS, 27, 1700, (170, 180, 176)), ("AI-generated content", SANSB, 26, 1746, j["accent"])):
        f2 = ImageFont.truetype(font, size); w = d.textlength(txt, font=f2); d.text(((W - w) / 2, yy), txt, font=f2, fill=c)
    return im
def trim(y):
    iv = librosa.effects.split(y, top_db=38, frame_length=1024, hop_length=256)
    return y[max(0, iv[0][0] - int(0.03 * SR)): min(len(y), iv[-1][1] + int(0.06 * SR))]
def rms(y): return float(np.sqrt(np.mean(y ** 2)) + 1e-9)
report = {}
for name, j in JOBS.items():
    src = f"{IN}/{j['src']}"; assert hashlib.sha256(open(src, "rb").read()).hexdigest() == j["src_sha"], "booked final hash mismatch"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s24le", f"{TMP}/{name}_src.wav"], check=True)
    full, _ = librosa.load(f"{TMP}/{name}_src.wav", sr=SR, mono=True)
    n = len(j["cards"]) + 1; segs, plan, qa = [], [], []
    card(j, j["title"], 0, n, title=True).save(f"{CARDS}/{name}_c1.png")
    lead = np.zeros(int(1.2 * SR), dtype=np.float32); segs.append(lead); plan.append((f"{name}_c1.png", 36))
    ref = rms(np.concatenate([full[int(a * SR):int(b * SR)] for t, (k, *r) in j["cards"] if k == "keep" for a, b in [r]]))
    for i, (text, spec) in enumerate(j["cards"]):
        card(j, text, i + 1, n).save(f"{CARDS}/{name}_c{i + 2}.png")
        if spec[0] == "keep": y = full[int((spec[1] - 0.04) * SR): int((spec[2] + 0.08) * SR)].copy(); how = f"booked final {spec[1]:.3f}-{spec[2]:.3f} s"
        else:
            y, _ = librosa.load(f"{IN}/{spec[1]}", sr=SR, mono=True); y = trim(y); y = y * (ref / rms(y)); how = f"new take {spec[1]}"
        tail = 1.0 if i == len(j["cards"]) - 1 else 0.45
        nfr = int(np.ceil((len(y) / SR + tail) * FPS)); seg = np.zeros(int(round(nfr / FPS * SR)), dtype=np.float32); seg[:len(y)] = y
        segs.append(seg); plan.append((f"{name}_c{i + 2}.png", nfr)); qa.append({"card": i + 2, "voice": how, "voice_seconds": round(len(y) / SR, 2), "card_seconds": round(nfr / FPS, 2), "words": text})
    mix = np.concatenate(segs); sf.write(f"{TMP}/{name}_raw.wav", mix, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{TMP}/{name}_raw.wav", "-af", f"loudnorm=I={j['lufs']}:TP=-1.5:LRA=11", "-ar", str(SR), "-c:a", "pcm_s24le", f"{TMP}/{name}_n.wav"], check=True)
    mx, _ = sf.read(f"{TMP}/{name}_n.wav", dtype="float32"); mx = mx[:len(mix)] if len(mx) >= len(mix) else np.pad(mx, (0, len(mix) - len(mx)))
    sf.write(f"{TMP}/{name}_mix.wav", mx, SR, subtype="PCM_24")
    with open(f"{TMP}/{name}_list.txt", "w") as f:
        for im, k in plan: f.write(f"file '{CARDS}/{im}'\nduration {k / FPS:.6f}\n")
        f.write(f"file '{CARDS}/{plan[-1][0]}'\n")
    total = sum(k for _, k in plan); dst = f"{OUT}/{name}-fix1.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/{name}_list.txt", "-vf", "fps=30,scale=1080:1920,format=yuv420p", "-frames:v", str(total), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-an", f"{TMP}/{name}_pic.mp4"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{TMP}/{name}_pic.mp4", "-i", f"{TMP}/{name}_mix.wav", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", dst], check=True)
    report[name] = {"file": os.path.basename(dst), "sha256": hashlib.sha256(open(dst, "rb").read()).hexdigest(), "seconds": round(total / FPS, 3), "title_card_seconds": 1.2, "cards": qa}
json.dump(report, open(f"{OUT}/REPORT.json", "w"), indent=1); print(json.dumps(report, indent=1))
