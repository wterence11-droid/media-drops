#!/usr/bin/env python3
"""Weekly production Sat Dec 13 2026 - carousel build (voice service down; carousels/scripts/captions only).
1080x1350 JPEG slides (C79: JPEG, never PNG). One folder per brand per house convention.
Usage: build_carousels.py <outdir>
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
ANTON = "/tmp/anton.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def F(p, s): return ImageFont.truetype(p, s)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def fit(d, text, path, maxw, maxh, start, minsize=30, lh=1.12):
    s = start
    while s >= minsize:
        f = F(path, s); ls = wrap(d, text, f, maxw)
        h = int(len(ls) * s * lh)
        if h <= maxh and all(d.textlength(l, font=f) <= maxw for l in ls): return f, ls, s
        s -= 2
    f = F(path, minsize); return f, wrap(d, text, f, maxw), minsize

def block(d, text, path, size, x, y, maxw, fill, lh=1.3):
    f = F(path, size); ls = wrap(d, text, f, maxw)
    for l in ls:
        d.text((x, y), l, font=f, fill=fill); y += int(size * lh)
    return y

def vgrad(w, h, top, bot):
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        k = y / max(1, h - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3))
        for x in range(w): px[x, y] = c
    return im.resize((w, h))

MARGIN = 84  # text safe margin; QA checks nothing within 60px of edges except bg

# ---------------------------------------------------------------- Footnote Unknown
FNU_BG = (244, 239, 226); FNU_RULE = (226, 219, 202); FNU_INK = (18, 18, 20)
FNU_RED = (204, 36, 36); FNU_YEL = (255, 214, 10); FNU_SUB = (120, 114, 100)

def fnu_base(idx, total):
    im = Image.new("RGB", (W, H), FNU_BG)
    d = ImageDraw.Draw(im)
    for y in range(300, 1140, 78): d.line([(90, y), (W - 90, y)], fill=FNU_RULE, width=2)
    d.line([(150, 0), (150, H)], fill=(232, 196, 190), width=3)
    d.rectangle([0, 78, W, 182], fill=FNU_INK)
    d.text((W // 2, 130), "FOOTNOTE UNKNOWN", font=F(ANTON, 56), fill=FNU_YEL, anchor="mm")
    d.text((W - 96, 130), "%d/%d" % (idx, total), font=F(MONOB, 34), fill=(180, 180, 184), anchor="rm")
    d.text((W // 2, H - 64), "AI-made visuals.", font=F(INTER, 28), fill=FNU_SUB, anchor="mm")
    return im, d

def fnu_cover(c):
    im, d = fnu_base(1, 6)
    f, ls, s = fit(d, c["hook"].upper(), ANTON, W - 300, 560, 118)
    y = 320
    lastw = 0
    for l in ls:
        d.text((190, y), l, font=f, fill=FNU_INK); lastw = d.textlength(l, font=f); y += int(s * 1.12)
    d.text((min(198 + lastw, W - 160), y - int(s * 1.0)), "*", font=F(ANTON, int(s * 0.9)), fill=FNU_RED)
    d.line([(190, y + 60), (560, y + 60)], fill=FNU_INK, width=5)
    d.text((190, y + 84), "*", font=F(ANTON, 72), fill=FNU_RED)
    block(d, c["sub"], SERIF, 44, 250, y + 96, W - 420, (30, 30, 34), lh=1.3)
    d.text((W - 96, H - 130), "SWIPE", font=F(MONOB, 36), fill=FNU_RED, anchor="rm")
    return im

def fnu_body(idx, label, head, body):
    im, d = fnu_base(idx, 6)
    d.text((190, 250), label.upper(), font=F(MONOB, 36), fill=FNU_RED)
    f, ls, s = fit(d, head, ANTON, W - 300, 330, 84)
    y = 320
    for l in ls:
        d.text((190, y), l, font=f, fill=FNU_INK); y += int(s * 1.12)
    y += 36
    d.line([(190, y), (W - 190, y)], fill=(180, 172, 150), width=3); y += 30
    block(d, body, SERIF, 42, 190, y, W - 340, (36, 36, 40), lh=1.34)
    return im

def fnu_end(c):
    im, d = fnu_base(6, 6)
    d.text((190, 260), "THE FOOTNOTE", font=F(MONOB, 36), fill=FNU_RED)
    f, ls, s = fit(d, c["payoff"], ANTON, W - 300, 400, 84)
    y = 330
    for l in ls:
        d.text((190, y), l, font=f, fill=FNU_INK); y += int(s * 1.12)
    y += 40
    block(d, "Source: " + c["source"], SERIF, 36, 190, y, W - 320, (90, 86, 76), lh=1.3)
    d.line([(190, 1050), (W - 190, 1050)], fill=(180, 172, 150), width=3)
    block(d, "Next case: " + c["next"] + "  -  follow for the file.", INTER_SB, 35, 190, 1078, W - 320, FNU_INK, lh=1.28)
    return im

# ---------------------------------------------------------------- The Come-Up
CU_TOP = (25, 32, 53); CU_BOT = (17, 23, 39); CU_GOLD = (233, 183, 80); CU_BODY = (226, 230, 238)

def cu_base(idx, total):
    im = vgrad(W, H, CU_TOP, CU_BOT)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([72, 84, 352, 136], radius=12, fill=CU_GOLD)
    d.text((212, 110), "THE COME-UP", font=F(INTER_B, 30), fill=(26, 26, 30), anchor="mm")
    d.text((W - 80, 110), "%d/%d" % (idx, total), font=F(INTER_SB, 30), fill=(150, 158, 176), anchor="rm")
    d.text((72, H - 96), "Educational only. Not financial advice. Example numbers.", font=F(INTER, 30), fill=(152, 160, 178))
    return im, d

def cu_cover(c):
    im, d = cu_base(1, 6)
    d.text((72, 232), c["kicker"].upper(), font=F(INTER_B, 40), fill=CU_GOLD)
    f, ls, s = fit(d, c["hook"], INTER_XB, W - 160, 520, 104)
    y = 320
    for l in ls:
        d.text((72, y), l, font=f, fill=(248, 249, 252)); y += int(s * 1.1)
    y += 30
    block(d, c["sub"], INTER_M, 44, 72, y, W - 180, CU_BODY, lh=1.32)
    d.text((W - 80, H - 170), "SWIPE →", font=F(INTER_B, 40), fill=CU_GOLD, anchor="rm")
    return im

def cu_body(idx, label, head, body):
    im, d = cu_base(idx, 6)
    d.text((72, 240), label.upper(), font=F(INTER_B, 38), fill=CU_GOLD)
    f, ls, s = fit(d, head, INTER_XB, W - 160, 300, 76)
    y = 316
    for l in ls:
        d.text((72, y), l, font=f, fill=(248, 249, 252)); y += int(s * 1.1)
    y += 34
    block(d, body, INTER_M, 42, 72, y, W - 170, CU_BODY, lh=1.36)
    return im

def cu_end(c):
    im, d = cu_base(6, 6)
    d.text((72, 240), "THE TAKEAWAY", font=F(INTER_B, 38), fill=CU_GOLD)
    f, ls, s = fit(d, c["payoff"], INTER_XB, W - 160, 420, 84)
    y = 320
    for l in ls:
        d.text((72, y), l, font=f, fill=(248, 249, 252)); y += int(s * 1.1)
    y += 40
    block(d, c["next"], INTER_M, 42, 72, y, W - 170, CU_BODY, lh=1.34)
    block(d, "Follow for the next move.", INTER_SB, 38, 72, 1130, W - 170, CU_GOLD, lh=1.3)
    return im

# ---------------------------------------------------------------- Well Kept
WK_BG = (240, 233, 216); WK_GREEN = (26, 58, 45); WK_GOLD = (176, 138, 62); WK_INK = (32, 34, 32)

def wk_base(idx, total):
    im = Image.new("RGB", (W, H), WK_BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=WK_GREEN)
    d.text((72, 85), "WELL KEPT", font=F(ANTON, 58), fill=(240, 233, 216), anchor="lm")
    d.text((W - 80, 85), "%d/%d" % (idx, total), font=F(INTER_SB, 32), fill=(196, 206, 196), anchor="rm")
    d.rectangle([0, 170, W, 182], fill=WK_GOLD)
    d.text((72, H - 96), "General information, not legal advice. Laws vary by state. AI-made visuals.",
           font=F(INTER, 28), fill=(118, 110, 92))
    return im, d

def wk_cover(c):
    im, d = wk_base(1, 6)
    d.text((72, 260), c["kicker"].upper(), font=F(INTER_B, 38), fill=WK_GOLD)
    f, ls, s = fit(d, c["hook"], SERIFB, W - 150, 520, 96)
    y = 336
    for l in ls:
        d.text((72, y), l, font=f, fill=WK_INK); y += int(s * 1.14)
    y += 30
    block(d, c["sub"], INTER_M, 42, 72, y, W - 170, (70, 72, 66), lh=1.34)
    d.text((W - 80, H - 170), "SWIPE →", font=F(INTER_B, 38), fill=WK_GREEN, anchor="rm")
    return im

def wk_body(idx, label, head, body):
    im, d = wk_base(idx, 6)
    d.text((72, 250), label.upper(), font=F(INTER_B, 36), fill=WK_GOLD)
    f, ls, s = fit(d, head, SERIFB, W - 150, 300, 72)
    y = 322
    for l in ls:
        d.text((72, y), l, font=f, fill=WK_INK); y += int(s * 1.14)
    y += 32
    block(d, body, INTER_M, 41, 72, y, W - 165, (56, 58, 54), lh=1.38)
    return im

def wk_end(c):
    im, d = wk_base(6, 6)
    d.text((72, 250), "KEEP IT IN THE FAMILY", font=F(INTER_B, 36), fill=WK_GOLD)
    f, ls, s = fit(d, c["payoff"], SERIFB, W - 150, 420, 80)
    y = 330
    for l in ls:
        d.text((72, y), l, font=f, fill=WK_INK); y += int(s * 1.14)
    y += 36
    block(d, "Source: " + c["source"], INTER, 34, 72, y, W - 165, (104, 98, 84), lh=1.32)
    block(d, c["next"] + "  Follow for the next rule.", INTER_SB, 36, 72, 1096, W - 165, WK_GREEN, lh=1.28)
    return im

# ---------------------------------------------------------------- What They Can't Do
WT_BG1 = (21, 23, 28); WT_BG2 = (15, 16, 20); WT_AMB = (255, 189, 46); WT_BODY = (224, 226, 232)

def wt_base(idx, total):
    im = vgrad(W, H, WT_BG1, WT_BG2)
    d = ImageDraw.Draw(im)
    d.text((72, 96), "WHAT THEY CAN'T DO", font=F(ANTON, 52), fill=WT_AMB)
    d.text((W - 80, 122), "%d/%d" % (idx, total), font=F(INTER_SB, 30), fill=(140, 144, 154), anchor="rm")
    d.line([(72, 176), (W - 72, 176)], fill=(60, 62, 70), width=3)
    d.text((72, H - 96), "Not legal advice. Laws vary by state. AI-made visuals.", font=F(INTER, 30), fill=(140, 144, 154))
    return im, d

def wt_cover(c):
    im, d = wt_base(1, 6)
    d.text((72, 250), c["kicker"].upper(), font=F(INTER_B, 38), fill=(170, 175, 186))
    f, ls, s = fit(d, c["hook"], ANTON, W - 150, 560, 110)
    y = 330
    for l in ls:
        d.text((72, y), l, font=f, fill=(250, 250, 252)); y += int(s * 1.1)
    y += 30
    block(d, c["sub"], INTER_M, 44, 72, y, W - 175, WT_BODY, lh=1.32)
    d.text((W - 80, H - 170), "SWIPE →", font=F(INTER_B, 40), fill=WT_AMB, anchor="rm")
    return im

def wt_body(idx, label, head, body):
    im, d = wt_base(idx, 6)
    d.text((72, 236), label.upper(), font=F(INTER_B, 36), fill=WT_AMB)
    f, ls, s = fit(d, head, ANTON, W - 150, 320, 84)
    y = 310
    for l in ls:
        d.text((72, y), l, font=f, fill=(250, 250, 252)); y += int(s * 1.1)
    y += 34
    block(d, body, INTER_M, 42, 72, y, W - 170, WT_BODY, lh=1.36)
    return im

def wt_end(c):
    im, d = wt_base(6, 6)
    d.text((72, 236), "THE RULE, ON FILE", font=F(INTER_B, 36), fill=WT_AMB)
    f, ls, s = fit(d, c["payoff"], ANTON, W - 150, 420, 92)
    y = 316
    for l in ls:
        d.text((72, y), l, font=f, fill=(250, 250, 252)); y += int(s * 1.1)
    y += 38
    block(d, "Source: " + c["source"], INTER, 34, 72, y, W - 170, (150, 154, 164), lh=1.32)
    block(d, c["next"] + "  Follow so you know the next one.", INTER_SB, 36, 72, 1096, W - 170, WT_AMB, lh=1.28)
    return im

# ---------------------------------------------------------------- Team Lead Ready
TL_BG = (246, 247, 249); TL_NAVY = (20, 39, 67); TL_COP = (192, 108, 60); TL_BODY = (58, 66, 80)

def tl_base(idx, total):
    im = Image.new("RGB", (W, H), TL_BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 16], fill=TL_COP)
    d.rounded_rectangle([72, 84, 430, 140], radius=10, fill=TL_NAVY)
    d.text((251, 112), "TEAM LEAD READY", font=F(INTER_B, 30), fill=(246, 247, 249), anchor="mm")
    d.text((W - 80, 112), "%d/%d" % (idx, total), font=F(INTER_SB, 30), fill=(140, 150, 166), anchor="rm")
    d.text((72, H - 96), "Management education. Scenes are fictional. AI-made visuals.", font=F(INTER, 29), fill=(134, 142, 156))
    return im, d

def tl_cover(c):
    im, d = tl_base(1, 6)
    d.text((72, 240), c["kicker"].upper(), font=F(INTER_B, 36), fill=TL_COP)
    f, ls, s = fit(d, c["hook"], INTER_XB, W - 150, 540, 96)
    y = 320
    for l in ls:
        d.text((72, y), l, font=f, fill=TL_NAVY); y += int(s * 1.12)
    y += 30
    block(d, c["sub"], INTER_M, 43, 72, y, W - 175, TL_BODY, lh=1.34)
    d.text((W - 80, H - 170), "SWIPE →", font=F(INTER_B, 38), fill=TL_COP, anchor="rm")
    return im

def tl_body(idx, label, head, body):
    im, d = tl_base(idx, 6)
    d.text((72, 236), label.upper(), font=F(INTER_B, 35), fill=TL_COP)
    f, ls, s = fit(d, head, INTER_XB, W - 150, 300, 72)
    y = 310
    for l in ls:
        d.text((72, y), l, font=f, fill=TL_NAVY); y += int(s * 1.12)
    y += 32
    block(d, body, INTER_M, 41, 72, y, W - 170, TL_BODY, lh=1.38)
    return im

def tl_end(c):
    im, d = tl_base(6, 6)
    d.text((72, 236), "TOMORROW'S MOVE", font=F(INTER_B, 35), fill=TL_COP)
    f, ls, s = fit(d, c["payoff"], INTER_XB, W - 150, 430, 80)
    y = 316
    for l in ls:
        d.text((72, y), l, font=f, fill=TL_NAVY); y += int(s * 1.12)
    y += 38
    block(d, c["next"] + "  Follow for the next hard moment.", INTER_SB, 38, 72, y + 10, W - 170, TL_COP, lh=1.3)
    return im

# ---------------------------------------------------------------- Side-Eye Bureau
SE_BG = (233, 221, 196); SE_INK = (40, 38, 34); SE_RED = (186, 44, 40)

def se_base(idx, total):
    im = Image.new("RGB", (W, H), SE_BG)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 7):
        if (y // 7) % 2: d.line([(0, y), (W, y)], fill=(229, 216, 189), width=3)
    d.rectangle([60, 60, W - 60, H - 60], outline=(120, 108, 86), width=4)
    d.text((W // 2, 130), "SIDE-EYE BUREAU", font=F(MONOB, 52), fill=SE_INK, anchor="mm")
    d.text((W // 2, 186), "DEPT. OF WORKPLACE OFFENSES", font=F(MONO, 28), fill=(110, 100, 80), anchor="mm")
    d.text((W - 96, 96), "%d/%d" % (idx, total), font=F(MONOB, 30), fill=(110, 100, 80), anchor="rm")
    d.text((W // 2, H - 100), "Original satire. Fictional. AI-made visuals.", font=F(MONO, 27), fill=(110, 100, 80), anchor="mm")
    return im, d

def se_cover(c):
    im, d = se_base(1, 6)
    d.text((96, 250), "CASE FILE #%s" % c["case"], font=F(MONOB, 40), fill=SE_RED)
    f, ls, s = fit(d, c["hook"].upper(), ANTON, W - 220, 460, 96)
    y = 330
    for l in ls:
        d.text((96, y), l, font=f, fill=SE_INK); y += int(s * 1.1)
    y += 30
    block(d, c["sub"], MONO, 36, 96, y, W - 210, (70, 64, 52), lh=1.4)
    st = Image.new("RGBA", (560, 170), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([6, 6, 554, 164], radius=16, outline=SE_RED + (235,), width=10)
    sd.text((280, 85), "OPEN FILE", font=F(ANTON, 76), fill=SE_RED + (235,), anchor="mm")
    st = st.rotate(-7, expand=True, resample=Image.BICUBIC)
    im.paste(st, (W - st.width - 90, H - st.height - 150), st)
    return im

def se_body(idx, label, head, body):
    im, d = se_base(idx, 6)
    d.text((96, 246), label.upper(), font=F(MONOB, 34), fill=SE_RED)
    f, ls, s = fit(d, head, ANTON, W - 210, 300, 76)
    y = 316
    for l in ls:
        d.text((96, y), l, font=f, fill=SE_INK); y += int(s * 1.1)
    y += 30
    block(d, body, MONO, 35, 96, y, W - 205, (60, 56, 46), lh=1.42)
    return im

def se_end(c):
    im, d = se_base(6, 6)
    d.text((96, 246), "RULING", font=F(MONOB, 34), fill=SE_RED)
    f, ls, s = fit(d, c["payoff"], ANTON, W - 210, 400, 84)
    y = 320
    for l in ls:
        d.text((96, y), l, font=f, fill=SE_INK); y += int(s * 1.1)
    y += 36
    block(d, c["next"] + "  Follow: the Bureau never closes.", MONOB, 34, 96, y, W - 205, SE_INK, lh=1.4)
    st = Image.new("RGBA", (620, 170), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([6, 6, 614, 164], radius=16, outline=SE_RED + (235,), width=10)
    sd.text((310, 85), "CASE FILED", font=F(ANTON, 72), fill=SE_RED + (235,), anchor="mm")
    st = st.rotate(-7, expand=True, resample=Image.BICUBIC)
    im.paste(st, (W - st.width - 90, H - st.height - 150), st)
    return im

# ---------------------------------------------------------------- Tested Workflows
TW_BG1 = (16, 22, 20); TW_BG2 = (12, 16, 15); TW_MINT = (94, 222, 160); TW_BODY = (214, 224, 218)

def tw_base(idx, total):
    im = vgrad(W, H, TW_BG1, TW_BG2)
    d = ImageDraw.Draw(im)
    d.text((72, 92), "TESTED WORKFLOWS", font=F(MONOB, 46), fill=TW_MINT)
    d.text((W - 80, 116), "%d/%d" % (idx, total), font=F(MONOB, 30), fill=(120, 136, 128), anchor="rm")
    d.line([(72, 168), (W - 72, 168)], fill=(44, 58, 52), width=3)
    d.text((72, H - 96), "General info, not tax advice. Example numbers. AI-made visuals.", font=F(INTER, 29), fill=(128, 142, 134))
    return im, d

def tw_cover(c):
    im, d = tw_base(1, 6)
    d.text((72, 240), c["kicker"].upper(), font=F(MONOB, 36), fill=(150, 164, 156))
    f, ls, s = fit(d, c["hook"], INTER_XB, W - 150, 540, 98)
    y = 320
    for l in ls:
        d.text((72, y), l, font=f, fill=(246, 250, 248)); y += int(s * 1.1)
    y += 30
    block(d, c["sub"], INTER_M, 43, 72, y, W - 175, TW_BODY, lh=1.34)
    d.text((W - 80, H - 170), "SWIPE →", font=F(INTER_B, 38), fill=TW_MINT, anchor="rm")
    return im

def tw_body(idx, label, head, body):
    im, d = tw_base(idx, 6)
    d.text((72, 236), label.upper(), font=F(MONOB, 34), fill=TW_MINT)
    f, ls, s = fit(d, head, INTER_XB, W - 150, 300, 72)
    y = 310
    for l in ls:
        d.text((72, y), l, font=f, fill=(246, 250, 248)); y += int(s * 1.12)
    y += 32
    block(d, body, INTER_M, 41, 72, y, W - 170, TW_BODY, lh=1.38)
    return im

def tw_end(c):
    im, d = tw_base(6, 6)
    d.text((72, 236), "TESTED. FILED.", font=F(MONOB, 34), fill=TW_MINT)
    f, ls, s = fit(d, c["payoff"], INTER_XB, W - 150, 420, 80)
    y = 316
    for l in ls:
        d.text((72, y), l, font=f, fill=(246, 250, 248)); y += int(s * 1.12)
    y += 36
    block(d, "Source: " + c["source"], INTER, 34, 72, y, W - 170, (140, 154, 146), lh=1.32)
    block(d, c["next"] + "  Follow for the next tested number.", INTER_SB, 35, 72, 1080, W - 170, TW_MINT, lh=1.28)
    return im

# ================================================================ CONTENT
# Each item: key, brand folder, slides built via that brand's renderers.
def build_all(out):
    jobs = []

    # ---------- FNU-C01 Somerton Man (Dec 15, 11:15)
    c = {"hook": "He died on a beach. Every label was cut out.",
         "sub": "Adelaide, Australia. December 1, 1948. A well-dressed man, no wallet, no name.",
         "payoff": "74 years without a name. A name at last - still not official.",
         "source": "Smithsonian Magazine; InDaily (Adelaide), July 2022 reporting.",
         "next": "The five children who vanished on Christmas Eve."}
    slides = [fnu_cover(c),
        fnu_body(2, "The find", "Somerton Beach, 1948", "On December 1, 1948, a man was found dead against the seawall at Somerton Beach, Adelaide. Clean-shaven, suit and tie. The labels had been cut out of his clothes. No wallet, no ID."),
        fnu_body(3, "The clue", "A scrap in a hidden pocket", "Months later, a tiny rolled scrap of paper was found in a fob pocket: \"Taman Shud\" - the final words of a Persian poetry book, meaning \"ended.\" The matching book turned up - with an unlisted phone number inside."),
        fnu_body(4, "The decades", "Code, theories, nothing", "Pencil letters in the book looked like a code. Nobody has ever cracked it. Spy theories grew for 70 years. Police exhumed the body in 2021 for DNA."),
        fnu_body(5, "The break", "2022: a name from a hair", "Researchers Derek Abbott and Colleen Fitzpatrick used DNA from hair kept in the man's plaster death mask, built a family tree, and named him: Carl \"Charles\" Webb, a Melbourne instrument maker, 43."),
        fnu_end(c)]
    jobs.append(("FNU", "FNU-C01-somerton", slides))

    # ---------- FNU-C02 Sodder children (Dec 15, 19:00)
    c = {"hook": "5 children went to bed. The fire left no trace of them.",
         "sub": "Fayetteville, West Virginia. Christmas Eve, 1945.",
         "payoff": "No remains. No answer. The billboard stood for over 30 years.",
         "source": "Smithsonian Magazine; NPR (2005), 'Mystery of Missing Children Haunts W.Va. Town.'",
         "next": "The woman in the valley with eight names."}
    slides = [fnu_cover(c),
        fnu_body(2, "The night", "December 24, 1945", "A fire broke out in the Sodder family home in Fayetteville, West Virginia, in the small hours after Christmas Eve. George, Jennie and four children got out. Five children - Maurice, Martha, Louis, Jennie and Betty - did not come down."),
        fnu_body(3, "The problem", "A fire that left nothing?", "The house burned to the ground in under an hour. Yet searchers reported no remains where five children should have been. Death certificates were issued on December 30 - the findings disputed by the family ever after."),
        fnu_body(4, "The oddities", "The night's strange details", "The ladder usually kept by the house was missing. George's trucks wouldn't start. The phone line had been cut - not burned. The family came to believe the children were taken, and wrote the FBI."),
        fnu_body(5, "The vigil", "A billboard on Route 16", "The Sodders rebuilt nothing on the site. They put up a billboard with the five children's faces and kept it standing for decades, updating the reward. Sightings were reported for years. None was ever confirmed."),
        fnu_end(c)]
    jobs.append(("FNU", "FNU-C02-sodder", slides))

    # ---------- FNU-C03 Isdal Woman (Dec 16, 11:15)
    c = {"hook": "She checked into 5 hotels under 8 names. Then the valley.",
         "sub": "Bergen, Norway. November 1970. Nobody has ever said who she was.",
         "payoff": "Science found where she grew up. Not who she was.",
         "source": "NRK / BBC 'Death in Ice Valley' investigation (2016-2018) reporting.",
         "next": "Two sisters, one crash - and the case that puzzled a professor."}
    slides = [fnu_cover(c),
        fnu_body(2, "The find", "Isdalen valley, 1970", "In late November 1970, hikers found a woman's burned body in Isdalen - \"the Ice Valley\" - outside Bergen, Norway. Police called it a likely suicide and closed the case within weeks. Few believed that was the whole story."),
        fnu_body(3, "The luggage", "Two suitcases at the station", "Police traced two suitcases left at Bergen station: wigs, glasses with no prescription, cash in several currencies - and clothing with every label removed. A notepad held coded entries. They matched her travels."),
        fnu_body(4, "The names", "Eight aliases, real hotels", "She had crisscrossed Norway staying at hotels under at least eight names, changing rooms, telling staff she was a traveling saleswoman or antiques dealer. Each identity checked out - until it didn't exist."),
        fnu_body(5, "The science", "2016: her teeth talk", "In a Norwegian first, NRK and police had isotope analysis run on her preserved jaw. Result: born around 1930, likely near Nuremberg, Germany, moving toward France as a child. DNA has found no database match."),
        fnu_end(c)]
    jobs.append(("FNU", "FNU-C03-isdal", slides))

    # ---------- FNU-C04 Pollock sisters (Dec 16, 19:00)
    c = {"hook": "The sisters died in 1957. Their parents say they came back.",
         "sub": "Hexham, England. A documented case a University of Virginia professor studied for decades.",
         "payoff": "Coincidence, family influence - or something unexplained. Documented either way.",
         "source": "Society for Psychical Research Psi Encyclopedia, 'Pollock Twins'; Ian Stevenson's published case studies.",
         "next": "The man on the beach with the cut-out labels."}
    slides = [fnu_cover(c),
        fnu_body(2, "The loss", "May 1957, Hexham", "Sisters Joanna, 11, and Jacqueline, 6, were walking to church in Hexham, England, when a car left the road and struck them. Both died. The case made the local papers - which is why there is a record at all."),
        fnu_body(3, "The twins", "October 1958", "The next year the Pollocks had identical twin girls, Gillian and Jennifer. The family reported marks on Jennifer matching Jacqueline's - a scar line and a birthmark - and, later, the twins asking for toys that had belonged to the dead sisters."),
        fnu_body(4, "The professor", "Stevenson takes the file", "Psychiatrist Ian Stevenson of the University of Virginia read about the case in 1963, verified the twins were identical, interviewed the family for years, and published it among his reincarnation-type case studies - calling it strong, never proven."),
        fnu_body(5, "The doubts", "The other explanation", "Skeptics, including author Ian Wilson, argue the memories came from the household itself: four older brothers, grieving parents, a father who expected the return. The twins' recollections faded by age five. Both sides are on the record."),
        fnu_end(c)]
    jobs.append(("FNU", "FNU-C04-pollock", slides))

    # ---------- WK-C01 Heirs property / UPHPA (Dec 15, 12:30)
    c = {"kicker": "Family land",
         "hook": "One heir can force the sale of the whole family land.",
         "sub": "Unless your state has changed the rule. Here is what \"heirs' property\" means.",
         "payoff": "Know whether your state has the Act before anyone files anything.",
         "source": "Uniform Law Commission, Uniform Partition of Heirs Property Act (UPHPA) summary.",
         "next": "Next: the deed that skips probate in California."}
    slides = [wk_cover(c),
        wk_body(2, "The trap", "What heirs' property is", "When land passes without a will, every heir owns a share of the whole - cousins, siblings, dozens of people over generations. Any single co-owner can ask a court to partition: historically, that often meant a forced sale of everything."),
        wk_body(3, "The fix", "The UPHPA", "The Uniform Partition of Heirs Property Act changes what happens when one co-owner - often an outside buyer who bought one heir's share - files for partition of inherited family land."),
        wk_body(4, "Protection 1", "Appraisal + first refusal", "Under the Act, the court first gets the property appraised at fair market value. The other family co-owners then get a window (45 days under the uniform text) to buy out the share of the person forcing the sale - at that appraised value."),
        wk_body(5, "Protection 2", "Open-market sale, not auction", "If a sale still happens, the Act prefers dividing the land where feasible, and otherwise an open-market sale with a broker - not a courthouse-steps auction - so the family's equity isn't sold for pennies."),
        wk_end(c)]
    jobs.append(("WK", "WK-C01-uphpa", slides))

    # ---------- WK-C02 California TOD deed (Dec 16, 12:30)
    c = {"kicker": "Keep the house",
         "hook": "California lets a home skip probate with one recorded deed.",
         "sub": "The revocable transfer on death deed - what it does and the deadline written into the law.",
         "payoff": "A tool with an expiration date in the statute. Check it before you rely on it.",
         "source": "California Probate Code sec. 5600 et seq. (SB 315, 2021).",
         "next": "Next: what \"heirs' property\" does to family land."}
    slides = [wk_cover(c),
        wk_body(2, "The tool", "A deed that waits", "California's revocable transfer on death (TOD) deed lets a homeowner record a deed today that passes the home to a named beneficiary at death - without probate. Until then, the owner keeps full ownership."),
        wk_body(3, "The key word", "Revocable", "The owner can revoke it or record a new one at any time. The beneficiary gets no rights while the owner is alive. That is the difference from adding someone to the title now - which can't be undone and has gift and tax consequences."),
        wk_body(4, "The rules", "Formalities matter", "California law sets strict signing formalities for these deeds and deadlines for recording. A deed that misses them can fail. The statute was revised in 2021 (SB 315) to add protections for owners and beneficiaries."),
        wk_body(5, "The deadline", "A sunset in the statute", "Probate Code sec. 5600 keeps this tool in effect only until January 1, 2032, unless the Legislature extends it. Deeds validly made before that date remain effective. If this is your plan, don't leave it as a someday task."),
        wk_end(c)]
    jobs.append(("WK", "WK-C02-catod", slides))

    # ---------- CU-C01 First $1,000 (Dec 15, 14:00)
    c = {"kicker": "First $1,000, then the next",
         "hook": "$1,000 saved is a system, not an event.",
         "sub": "The starter plan, with real arithmetic. Example numbers throughout.",
         "payoff": "$1,000 is week 36 at $27 - or week 20 at $50.",
         "next": "The next move: point the same transfer at the next $1,000."}
    slides = [cu_cover(c),
        cu_body(2, "The math", "$27 a week is the engine", "$27 x 37 weeks = $999. One automatic transfer, every payday, before anything else moves. If $27 is too heavy this month, $15 still builds the habit - the amount can grow later."),
        cu_body(3, "Order of operations", "Where it sits", "Keep it in a separate account from spending - out of sight of the debit card. The point of the wall between accounts isn't interest. It's friction: transfers back take a day you'll use to change your mind."),
        cu_body(4, "The accelerators", "Found money goes to the fund", "Tax refund, side gig, sold items, overtime: in this example plan, 100% of irregular money goes to the fund until $1,000. A $200 refund plus $27 weekly moves the finish line up by 7 weeks."),
        cu_body(5, "The defense", "What it's for", "The fund's job is boring: the tire, the co-pay, the fee you didn't see coming - handled without a card balance. Every hit it absorbs is interest you never owe. Refill it first after every use."),
        cu_end(c)]
    jobs.append(("CU", "CU-C01-first1000", slides))

    # ---------- CU-C02 Snowball vs avalanche (Dec 16, 14:00)
    c = {"kicker": "Debt payoff, two ways",
         "hook": "Same debts. Same money. Two different orders.",
         "sub": "Snowball vs. avalanche, with one worked example. Example numbers throughout.",
         "payoff": "Avalanche saves interest. Snowball saves motivation. Finished beats perfect.",
         "next": "Next worked example: what one extra payment does to a balance."}
    slides = [cu_cover(c),
        cu_body(2, "The setup", "Two example debts", "Card A: $1,200 at 27% APR, minimum $35. Card B: $3,000 at 19% APR, minimum $60. You have $250 a month total for debt. Both plans pay every minimum first - the $155 left over is the strategy."),
        cu_body(3, "Snowball", "Smallest balance first", "Extra $155 goes to Card A (smaller balance). A is gone in about 8 months - a fast, visible win - then A's whole payment rolls onto B. Wins early, slightly more interest overall."),
        cu_body(4, "Avalanche", "Highest rate first", "Extra $155 goes to Card A here too - because in this example the smaller debt also has the higher rate. When the highest-rate debt isn't the smallest, avalanche targets it first and always minimizes total interest."),
        cu_body(5, "The real rule", "The order matters less than the extra", "In this example, the $155 extra - not the ordering - does nearly all the work. Either method clears both cards in under 2 years; minimums alone take far longer. Pick the one you'll stick to."),
        cu_end(c)]
    jobs.append(("CU", "CU-C02-snowball", slides))

    # ---------- WTCD-C01 Calls at work (Dec 15, 15:30)
    c = {"kicker": "Your rights, on file",
         "hook": "Can a debt collector call you at work?",
         "sub": "There's a federal rule for exactly this - and one sentence that triggers it.",
         "payoff": "\"My employer doesn't allow these calls at work.\" Say it, note the date.",
         "source": "Regulation F, 12 CFR 1006.6(b) (CFPB); FDCPA sec. 805.",
         "next": "Next question: can they post about your debt on social media?"}
    slides = [wt_cover(c),
        wt_body(2, "The rule", "Not if they know it's off-limits", "Under federal debt-collection rules, a collector may not contact you at your job once it knows your employer prohibits those communications. The rule lives in Regulation F, 12 CFR 1006.6(b)."),
        wt_body(3, "The trigger", "They have to be told", "The protection switches on when the collector knows. Nothing fancy required: telling the caller your employer doesn't allow collection calls at work is what puts them on notice. Write down the date and time you said it."),
        wt_body(4, "Also off-limits", "Odd hours, odd places", "The same section bars contact at times or places the collector knows are inconvenient - and before 8 a.m. or after 9 p.m. your time is presumed inconvenient. You can also tell them a specific place doesn't work."),
        wt_body(5, "If they keep calling", "Paper beats memory", "Log every call after your notice: date, time, number. Continued workplace contact after notice is the kind of violation you can complain about to the CFPB - and that consumer attorneys look for."),
        wt_end(c)]
    jobs.append(("WTCD", "WTCD-C01-workcalls", slides))

    # ---------- WTCD-C02 Social media (Dec 16, 15:30)
    c = {"kicker": "Your rights, on file",
         "hook": "Can a collector post about your debt on social media?",
         "sub": "No - not where anyone else can see it. The rule is newer than you think.",
         "payoff": "Public post about your debt: prohibited. DM without an opt-out: report it.",
         "source": "Regulation F, 12 CFR 1006.22(f) and 1006.6 (CFPB).",
         "next": "Next question: can they call you at work?"}
    slides = [wt_cover(c),
        wt_body(2, "The rule", "Nothing viewable by others", "Regulation F (12 CFR 1006.22(f)) prohibits a debt collector from posting any message about collecting a debt on a social media page viewable by the general public - or by your contacts."),
        wt_body(3, "The DM exception", "Private messages are different", "A collector may send a truly private message. But there are strings: they have to identify themselves as a debt collector, and give you a simple, free way to opt out of being contacted on that platform."),
        wt_body(4, "The opt-out", "Use it in writing", "Reply once: \"Do not contact me on this platform.\" Screenshot your message and their profile first. Under the rules they can't charge a fee for opting out, and the request applies to that address or account."),
        wt_body(5, "If they break it", "Friend requests count too", "A collector hiding behind a fake profile to reach your friends list, or posting where contacts can see - that's the conduct this rule was written for. Screenshot everything; complaints go to the CFPB with the evidence attached."),
        wt_end(c)]
    jobs.append(("WTCD", "WTCD-C02-socialmedia", slides))

    # ---------- TLR-C01 Skit E day-after carousel (Dec 15, 13:00)  [C70: skit's best line = slide 1]
    c = {"kicker": "From Friday's skit",
         "hook": "Stop asking \"does that make sense?\"",
         "sub": "It's the most common question new managers ask - and it almost never gets a true answer.",
         "payoff": "Questions that assume confusion exists get honest answers.",
         "next": "The skit is on the channel now."}
    slides = [tl_cover(c),
        tl_body(2, "The problem", "It invites exactly one answer", "\"Does that make sense?\" offers your team a yes/no door - and \"no\" costs them something to say out loud. So you get \"yes,\" the nod, and a redo three days later. The question tested comprehension. It measured politeness."),
        tl_body(3, "Swap 1", "\"What questions do you have?\"", "Not \"any questions?\" - \"what questions.\" The phrasing assumes questions exist, so asking one stops being an admission. Then count to five in your head. The silence is where the real question lives."),
        tl_body(4, "Swap 2", "\"Walk me through your first step.\"", "If the plan transferred, they can say what happens first. If it didn't, you find out now - in the room - instead of Thursday. It also tells you which part of your explanation actually landed."),
        tl_body(5, "Swap 3", "\"What part is still fuzzy?\"", "Same trick as swap 1: it presumes something is fuzzy, because something always is. You're not asking whether you explained it well. You're asking where the map still has blank spots - a question with a real answer."),
        tl_end(c)]
    jobs.append(("TLR", "TLR-C01-makesense", slides))

    # ---------- TLR-C02 Vague praise (Dec 16, 13:00)
    c = {"kicker": "Feedback that lands",
         "hook": "Vague praise is invisible.",
         "sub": "\"Great job\" costs nothing and changes nothing. Here's the 20-second version that does.",
         "payoff": "Behavior + impact + name it in 20 seconds. That's the whole skill.",
         "next": "Tomorrow at standup: one specific thank-you, out loud."}
    slides = [tl_cover(c),
        tl_body(2, "The problem", "\"Great job\" doesn't repeat", "Praise is supposed to be a signal: do this again. \"Great job team\" carries no information - nobody knows which behavior earned it, so nobody can repeat it on purpose. It reads as mood, not feedback."),
        tl_body(3, "The formula", "Behavior, then impact", "\"When you flagged the stock issue before the order went out [behavior], we saved the whole weekend shift from a redo [impact].\" Two clauses. Twenty seconds. Now the behavior has a name and a reason to happen again."),
        tl_body(4, "The multiplier", "Specific praise travels", "Said in front of the team, specific praise teaches everyone what good looks like - without a policy memo. Said in a 1:1, it tells a quiet performer you actually see their work, not just their output."),
        tl_body(5, "The habit", "One a day, written down", "End of day, one line in your notes: who did what, what it changed. If you can't fill the line, you weren't watching - that's tomorrow's job. Three weeks of this and your team repeats its best behaviors on purpose."),
        tl_end(c)]
    jobs.append(("TLR", "TLR-C02-vaguepraise", slides))

    # ---------- SEB-C032 (Dec 15, 12:30)
    c = {"case": "032",
         "hook": "The 4:58 PM \"quick question\"",
         "sub": "EXHIBIT A: a calendar invite titled 'Quick sync' - scheduled for 4:58 PM on a Friday.",
         "payoff": "Ruling: nothing asked at 4:58 PM Friday is quick. Case filed.",
         "next": "Submit evidence in the comments."}
    slides = [se_cover(c),
        se_body(2, "Exhibit A", "\"Got a sec?\"", "The message arrives at 4:58 PM. It contains no question. It contains only the request for a sec. The question itself is being held hostage pending your reply, which guarantees the sec happens at 5:04."),
        se_body(3, "Exhibit B", "The question is never quick", "Forensics confirm: 'quick question' is load-bearing vocabulary. Recorded specimens include budget reallocations, org chart changes, and 'thoughts on the deck?' where the deck is 44 slides."),
        se_body(4, "Exhibit C", "The Friday modifier", "On Fridays after 4:30, 'quick' undergoes a documented inversion. The Bureau's actuaries price a Friday 4:58 'quick question' at a median of 23 minutes and one ruined commute playlist."),
        se_body(5, "Precedent", "Bureau case law", "See Case #014 (the 'per my last email' incident) and Case #029 (the meeting that could have been a message that could have been nothing). The pattern holds: urgency invented after 4:30 PM is a scheduling crime."),
        se_end(c)]
    jobs.append(("SEB", "SEB-C032-quickquestion", slides))

    # ---------- TW-C01 Home office (Dec 15, 11:15)
    c = {"kicker": "Deduction math",
         "hook": "The $5-per-square-foot home office shortcut",
         "sub": "The IRS simplified option, with one worked example. For the self-employed - not W-2 employees.",
         "payoff": "150 sq ft = $750 off taxable income, no receipts spreadsheet.",
         "source": "IRS, 'Simplified option for home office deduction' (irs.gov).",
         "next": "Next tested number: the mileage log that survives an audit."}
    slides = [tw_cover(c),
        tw_body(2, "The rule", "$5 x square feet, capped", "The IRS simplified option: deduct $5 per square foot of home space used for business, up to 300 square feet. Maximum deduction: $1,500 a year. No utility bills to split, no depreciation schedule."),
        tw_body(3, "The catch", "Regular AND exclusive", "The space must be used regularly and exclusively for the business - a desk corner that's only a desk corner counts; the kitchen table does not. And since 2018, W-2 employees can't take this at all. Self-employed and contractors can."),
        tw_body(4, "Worked example", "A 10x15 cleaning-biz office", "Spare room, 150 sq ft, used only for scheduling, invoicing and supply storage: 150 x $5 = $750 deducted. On Schedule C it's two entries - home square footage and office square footage. That's the whole filing."),
        tw_body(5, "The alternative", "When to do it the hard way", "The regular method (actual expenses, prorated) usually wins with a big office or high housing costs - but it means records and depreciation recapture later. Run both once; keep the bigger number, and the simpler life if it's close."),
        tw_end(c)]
    jobs.append(("TW", "TW-C01-homeoffice", slides))

    # ---------- render all
    manifest = []
    for brand, key, slides in jobs:
        folder = os.path.join(out, brand, "20261215run")
        os.makedirs(folder, exist_ok=True)
        for i, im in enumerate(slides, 1):
            p = os.path.join(folder, "%s_s%d.jpg" % (key, i))
            im.save(p, "JPEG", quality=92, optimize=True)
            manifest.append(p)
    return manifest

if __name__ == "__main__":
    out = sys.argv[1]
    m = build_all(out)
    print("built %d slides" % len(m))
    for p in m: print(p)
