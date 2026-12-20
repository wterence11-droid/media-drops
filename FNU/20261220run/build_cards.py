#!/usr/bin/env python3
"""FNU 2026-12-20 run: render card stills for every asset in SCRIPTS_FINAL.json.

Look: dark case-file. Near-black ground, cream typed file card, red stamp accents.
Vertical 1080x1920: top 250 px and bottom 420 px kept clear (plain ground only).
Landscape 1920x1080 for the long-form.
Narration caption burned per card inside the safe zone. Sources printed on card.
"""
import json, os, sys, hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = json.load(open(os.path.join(ROOT, "SCRIPTS_FINAL.json")))

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

GROUND = (14, 15, 18)
CREAM = (238, 231, 214)
CREAM_DIM = (216, 208, 188)
INK = (32, 30, 27)
INK_SOFT = (74, 70, 63)
RED = (178, 44, 38)
GOLD = (196, 160, 86)
WHITE = (242, 242, 240)
GREY = (150, 150, 148)

def F(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def stamp(draw, xy, text, font, color=RED):
    x, y = xy
    pad = 14
    tw = draw.textlength(text, font=font)
    th = font.size
    draw.rectangle([x, y, x + tw + 2 * pad, y + th + 2 * pad - 4], outline=color, width=4)
    draw.text((x + pad, y + pad - 4), text, font=font, fill=color)
    return y + th + 2 * pad

def card_vertical(asset, idx, card, n_cards, out):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), GROUND)
    d = ImageDraw.Draw(img)
    # faint ground texture lines (kept out of safe zones)
    for yy in range(260, 1500, 60):
        d.line([(0, yy), (W, yy)], fill=(18, 19, 23), width=1)

    # brand tab (starts below 250 safe zone)
    tab_f = F(MONO_B, 30)
    tab = "FOOTNOTE UNKNOWN \u00b7 CASE FILE"
    tw = d.textlength(tab, font=tab_f)
    d.text(((W - tw) / 2, 268), tab, font=tab_f, fill=GOLD)
    d.line([(W / 2 - tw / 2, 312), (W / 2 + tw / 2, 312)], fill=GOLD, width=2)

    # cream file card
    cx0, cy0, cx1, cy1 = 70, 350, W - 70, 1100
    d.rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], fill=(6, 6, 8))  # shadow
    d.rectangle([cx0, cy0, cx1, cy1], fill=CREAM)
    # file tab
    d.rectangle([cx0, cy0 - 36, cx0 + 330, cy0], fill=CREAM_DIM)
    d.text((cx0 + 18, cy0 - 32), f"FILE {idx+1:02d}/{n_cards:02d}", font=F(MONO_B, 24), fill=INK_SOFT)
    # punched holes
    for hx in (cx0 + 60, (cx0 + cx1) / 2, cx1 - 60):
        d.ellipse([hx - 9, cy0 + 24 - 9, hx + 9, cy0 + 24 + 9], fill=GROUND)
    # sub line (typed, above head)
    sub_f = F(MONO, 30)
    sub_lines = wrap(d, card["sub"], sub_f, cx1 - cx0 - 120)
    yy = cy0 + 70
    for ln in sub_lines:
        d.text((cx0 + 60, yy), ln, font=sub_f, fill=INK_SOFT)
        yy += 40
    d.line([(cx0 + 60, yy + 8), (cx1 - 60, yy + 8)], fill=INK_SOFT, width=2)
    # headline (serif bold, big)
    head_f = F(SERIF_B, 78)
    hl = wrap(d, card["head"], head_f, cx1 - cx0 - 120)
    if len(hl) > 3:
        head_f = F(SERIF_B, 62)
        hl = wrap(d, card["head"], head_f, cx1 - cx0 - 120)
    yy += 40
    for ln in hl:
        d.text((cx0 + 60, yy), ln, font=head_f, fill=INK)
        yy += head_f.size + 14
    # sources line (on the card, small) above the stamp zone
    src_f = F(MONO, 24)
    src = "SOURCES: " + "; ".join(asset["sources"])
    src_lines = wrap(d, src, src_f, cx1 - cx0 - 120)[:2]
    syy = cy1 - 196
    for ln in src_lines:
        d.text((cx0 + 60, syy), ln, font=src_f, fill=INK_SOFT)
        syy += 30
    d.line([(cx0 + 60, cy1 - 206), (cx1 - 60, cy1 - 206)], fill=(190, 182, 164), width=2)

    # red stamp bottom of card (own clear zone)
    st_f = F(MONO_B, 34)
    st_text = "ON THE RECORD"
    sw = d.textlength(st_text, font=st_f)
    sx = cx1 - 60 - sw - 28
    sy = cy1 - 112
    tmp = Image.new("RGBA", (int(sw) + 60, 90), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rectangle([0, 0, int(sw) + 56, 76], outline=RED + (210,), width=4)
    td.text((28, 18), st_text, font=st_f, fill=RED + (210,))
    tmp = tmp.rotate(3, expand=True, resample=Image.BICUBIC)
    img.paste(tmp, (int(sx), int(sy)), tmp)
    d.text((cx0 + 60, cy1 - 96), "FOOTNOTE UNKNOWN", font=F(MONO_B, 28), fill=INK_SOFT)

    # narration caption (safe zone: between 1130 and 1456, footer at 1464)
    cap_space = 1400 - 1130
    cap_f, cap_lines = None, None
    for size in (44, 40, 36, 32, 28, 24):
        f = F(SANS_B, size)
        lines = wrap(d, card["narration"], f, W - 170)
        if len(lines) * (size + 13) <= cap_space:
            cap_f, cap_lines = f, lines
            break
    if cap_f is None:
        cap_f = F(SANS_B, 24); cap_lines = wrap(d, card["narration"], cap_f, W - 170)
    line_h = cap_f.size + 13
    cap_top = 1130
    for i, ln in enumerate(cap_lines):
        lw = d.textlength(ln, font=cap_f)
        d.text(((W - lw) / 2, cap_top + i * line_h), ln, font=cap_f, fill=WHITE)
    # footer label inside safe area
    foot_f = F(MONO, 26)
    foot = "AI voice \u00b7 AI-assisted visuals \u00b7 sources on screen"
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, 1410), foot, font=foot_f, fill=GREY)
    img.save(out, quality=95)

def card_landscape(asset, idx, card, n_cards, out):
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), GROUND)
    d = ImageDraw.Draw(img)
    for yy in range(0, H, 60):
        d.line([(0, yy), (W, yy)], fill=(18, 19, 23), width=1)
    tab_f = F(MONO_B, 28)
    d.text((80, 50), "FOOTNOTE UNKNOWN \u00b7 THE POLLOCK FILE", font=tab_f, fill=GOLD)
    d.text((W - 320, 50), f"FILE {idx+1:02d}/{n_cards:02d}", font=tab_f, fill=GREY)
    # cream card left
    cx0, cy0, cx1, cy1 = 80, 130, 1130, 640
    d.rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], fill=(6, 6, 8))
    d.rectangle([cx0, cy0, cx1, cy1], fill=CREAM)
    for hx in (cx0 + 60, (cx0 + cx1) / 2, cx1 - 60):
        d.ellipse([hx - 9, cy0 + 24 - 9, hx + 9, cy0 + 24 + 9], fill=GROUND)
    sub_f = F(MONO, 30)
    yy = cy0 + 64
    for ln in wrap(d, card["sub"], sub_f, cx1 - cx0 - 120):
        d.text((cx0 + 60, yy), ln, font=sub_f, fill=INK_SOFT); yy += 40
    d.line([(cx0 + 60, yy + 8), (cx1 - 60, yy + 8)], fill=INK_SOFT, width=2)
    head_f = F(SERIF_B, 72)
    hl = wrap(d, card["head"], head_f, cx1 - cx0 - 120)
    if len(hl) > 2:
        head_f = F(SERIF_B, 58); hl = wrap(d, card["head"], head_f, cx1 - cx0 - 120)
    yy += 40
    for ln in hl:
        d.text((cx0 + 60, yy), ln, font=head_f, fill=INK); yy += head_f.size + 14
    st_f = F(MONO_B, 32)
    st_text = "ON THE RECORD"
    sw = d.textlength(st_text, font=st_f)
    tmp = Image.new("RGBA", (int(sw) + 60, 84), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rectangle([0, 0, int(sw) + 56, 72], outline=RED + (210,), width=4)
    td.text((28, 16), st_text, font=st_f, fill=RED + (210,))
    tmp = tmp.rotate(3, expand=True, resample=Image.BICUBIC)
    img.paste(tmp, (int(cx1 - sw - 120), cy1 - 104), tmp)
    # right rail: sources
    src_f = F(MONO, 26)
    d.text((1200, 160), "SOURCES", font=F(MONO_B, 30), fill=GOLD)
    syy = 210
    for s in asset["sources"]:
        for ln in wrap(d, "\u2022 " + s, src_f, W - 1200 - 90):
            d.text((1200, syy), ln, font=src_f, fill=GREY); syy += 36
        syy += 10
    d.text((1200, syy + 10), "Reported framing.\nNo explanation is asserted.", font=src_f, fill=GREY)
    # caption lower third (below the card, above footer): y 690..1020
    cap_space = 1020 - 690
    cap_f, cap_lines = None, None
    for size in (42, 38, 34, 30, 26):
        f = F(SANS_B, size)
        lines = wrap(d, card["narration"], f, W - 320)
        if len(lines) * (size + 12) <= cap_space:
            cap_f, cap_lines = f, lines
            break
    if cap_f is None:
        cap_f = F(SANS_B, 26); cap_lines = wrap(d, card["narration"], cap_f, W - 320)
    line_h = cap_f.size + 12
    cap_top = 690
    for i, ln in enumerate(cap_lines):
        lw = d.textlength(ln, font=cap_f)
        d.text(((W - lw) / 2, cap_top + i * line_h), ln, font=cap_f, fill=WHITE)
    foot_f = F(MONO, 24)
    d.text((80, H - 44), "AI voice \u00b7 AI-assisted visuals", font=foot_f, fill=GREY)
    img.save(out, quality=95)

def main():
    for asset in SCRIPTS["assets"]:
        adir = os.path.join(ROOT, "cards", asset["id"])
        os.makedirs(adir, exist_ok=True)
        n = len(asset["cards"])
        for i, card in enumerate(asset["cards"]):
            out = os.path.join(adir, f"c{i:02d}.png")
            if asset["kind"] == "longform":
                card_landscape(asset, i, card, n, out)
            else:
                card_vertical(asset, i, card, n, out)
        print(asset["id"], n, "cards")

if __name__ == "__main__":
    main()
