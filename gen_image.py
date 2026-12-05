#!/usr/bin/env python3
"""news-image-20261204 entry: render a 1024x1024 newspaper front page that
sums up Friday 4 December 2026's world news in one image.

Offline, deterministic: fixed layout, system DejaVu fonts, no randomness,
no timestamps. Output: /output/entry.png (or argv[1] / ./entry.png locally).
Body text auto-shrinks to fit its panel, so nothing ever spills out.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 241, 229)
INK = (18, 18, 18)
PANEL_BG = (255, 253, 247)
RED = (164, 22, 27)
NAVY = (23, 54, 93)
TEAL = (10, 96, 96)
GOLD = (146, 96, 10)
GREY = (92, 88, 80)
RULE = (30, 30, 30)
BODY_INK = (40, 40, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def block_height(fnt, n_lines, line_gap):
    asc, desc = fnt.getmetrics()
    return n_lines * (asc + desc + line_gap)


def draw_block(draw, x, y, text, fnt, fill, max_w, line_gap=5):
    asc, desc = fnt.getmetrics()
    lh = asc + desc + line_gap
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def fit_body(draw, text, max_w, max_h, start_size, min_size=15, line_gap=5):
    """Largest DejaVu Sans size whose wrapped block fits max_h."""
    size = start_size
    while size > min_size:
        f = font(SANS, size)
        lines = wrap(draw, text, f, max_w)
        if block_height(f, len(lines), line_gap) <= max_h:
            return f
        size -= 1
    return font(SANS, min_size)


def fit_one_line(draw, text, path, start_size, max_w, min_size=12):
    size = start_size
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, min_size)


def panel(draw, box, kicker, kicker_color, headline, headline_size,
          body, body_start):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL_BG, outline=RULE, width=3)
    pad = 20
    tx = x0 + pad
    tw = (x1 - x0) - 2 * pad
    y = y0 + 14
    kf = fit_one_line(draw, kicker, SANS_BOLD, 20, tw)
    draw.text((tx, y), kicker, font=kf, fill=kicker_color)
    y += 32
    draw.line([(tx, y), (x1 - pad, y)], fill=kicker_color, width=2)
    y += 10
    hf = font(SANS_BOLD, headline_size)
    y = draw_block(draw, tx, y, headline, hf, INK, tw, line_gap=4)
    y += 6
    bf = fit_body(draw, body, tw, y1 - y - 12, body_start)
    draw_block(draw, tx, y, body, bf, BODY_INK, tw, line_gap=5)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 88], fill=(12, 12, 12))
    title = "FRIDAY 4 DECEMBER 2026 · WORLD IN ONE IMAGE"
    tf = fit_one_line(d, title, SERIF_BOLD, 37, W - 40)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 24), title, font=tf, fill=(250, 248, 240))
    d.rectangle([0, 88, W, 94], fill=RED)

    # ---- Lead story: Gonzalez returns to Venezuela ----------------------
    lead = (28, 110, 996, 452)
    d.rectangle(lead, fill=PANEL_BG, outline=RULE, width=3)
    bx = lead[0] + 3
    seg = (lead[3] - lead[1] - 6) // 3
    for i, col in enumerate([(252, 209, 22), (0, 56, 147), (206, 17, 38)]):
        d.rectangle([bx, lead[1] + 3 + i * seg, bx + 14,
                     lead[1] + 3 + (i + 1) * seg], fill=col)
    tx = lead[0] + 44
    tw = lead[2] - tx - 26
    y = lead[1] + 20
    kf = font(SANS_BOLD, 24)
    d.text((tx, y), "VENEZUELA — TOP STORY", font=kf, fill=RED)
    y += 42
    hf = font(SANS_BOLD, 52)
    y = draw_block(d, tx, y,
                   "GONZÁLEZ RETURNS HOME TO VENEZUELA",
                   hf, INK, tw, line_gap=5)
    y += 10
    body = ("Exiled opposition leader Edmundo González flies home after "
            "the fall of Maduro, welcomed by María Corina Machado as "
            "jubilant crowds in Caracas chant: “Elections now!”")
    bf = fit_body(d, body, tw, lead[3] - y - 14, 27)
    draw_block(d, tx, y, body, bf, BODY_INK, tw, line_gap=6)

    # ---- Row A: three small panels --------------------------------------
    panel(d, (28, 468, 336, 706),
          "CHIP WARS · WASHINGTON", NAVY,
          "NVIDIA'S HUANG FACES THE SENATE", 26,
          "Jensen Huang testifies on chip smuggling — admits Nvidia "
          "chips reached China despite US controls.",
          body_start=19)
    panel(d, (358, 468, 666, 706),
          "UKRAINE WAR · BERLIN", RED,
          "GERMANY SUMMONS RUSSIA'S ENVOY", 26,
          "Berlin summons Russia's envoy over the Kyiv drone strike, "
          "pledges more IRIS-T missiles to Ukraine.",
          body_start=19)
    panel(d, (688, 468, 996, 706),
          "WASHINGTON · GAZA", NAVY,
          "TRUMP SIGNS PERMITTING REFORM", 26,
          "Trump signs permitting reform; a 500-strong stabilisation "
          "force heads to Gaza within 60 days.",
          body_start=19)

    # ---- Row B: two wide panels ------------------------------------------
    panel(d, (28, 722, 500, 970),
          "CLIMATE · WMO", TEAL,
          "STRONGEST EL NIÑO SINCE 1950", 30,
          "WMO warns the strongest El Niño since records began in 1950 "
          "will last into 2027, fuelling extreme weather around the "
          "world.",
          body_start=21)
    panel(d, (524, 722, 996, 970),
          "MARKETS · CRYPTO", GOLD,
          "BITCOIN'S WORST DAY IN 4 YEARS", 30,
          "Bitcoin posts its biggest one-day fall in four years as tech "
          "giants jointly warn AI is weakening encryption; oil slips "
          "about $2.",
          body_start=21)

    # ---- Footer ----------------------------------------------------------
    foot = "ONE IMAGE · SIX STORIES · THE WORLD ON FRIDAY 4 DECEMBER 2026"
    ff = fit_one_line(d, foot, SANS_BOLD, 19, W - 56)
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, 984), foot, font=ff, fill=GREY)

    # ---- Save ------------------------------------------------------------
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(out, format="PNG", optimize=False)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
