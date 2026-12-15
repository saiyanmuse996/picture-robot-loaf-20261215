"""Loaf achieved: a flour-dusted robot hoists its lopsided sourdough."""

import os
import random

from PIL import Image, ImageDraw

S = 2  # supersample, drawn at 2048 and shrunk to 1024
W = 1024 * S
INK = (74, 44, 32)
CREAM = (253, 240, 214)
WALL = (250, 225, 188)
TEAL = (64, 145, 140)
TEAL_D = (38, 105, 102)
CORAL = (232, 106, 84)
GOLD = (238, 172, 84)
GOLD_D = (196, 116, 52)
WHITE = (255, 252, 245)
MINT = (178, 222, 205)
FACE = (35, 62, 66)
GLOW = (255, 214, 110)
PINK = (244, 150, 140)


def sc(v):
    return int(v * S)


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(d, x0, y0, x1, y1, fill, outline=INK, width=5):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline, width=sc(width))


def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, width=5):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width))


def line(d, pts, fill=INK, width=6):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")


def poly(d, pts, fill, outline=INK, width=5):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def puff(d, cx, cy, r, fill=WHITE):
    for dx, dy, rr in [(-0.55, 0.15, 0.62), (0, -0.25, 0.8), (0.55, 0.15, 0.62), (0, 0.3, 0.7)]:
        ell(d, cx + dx * r - rr * r, cy + dy * r - rr * r,
            cx + dx * r + rr * r, cy + dy * r + rr * r, fill, outline=None, width=1)


def draw():
    img = Image.new("RGB", (W, W), WALL)
    d = ImageDraw.Draw(img)
    rng = random.Random(7)

    # kitchen: tiled backsplash, window, shelf, lamp
    d.rectangle(box(0, 560, 1024, 800), fill=(168, 214, 205))
    for x in range(0, 1025, 128):
        line(d, [(x, 560), (x, 800)], fill=(140, 192, 183), width=4)
    line(d, [(0, 680), (1024, 680)], fill=(140, 192, 183), width=4)
    rrect(d, 70, 90, 320, 420, 90, (255, 244, 205))
    ell(d, 120, 130, 215, 225, GLOW, outline=None)
    line(d, [(195, 90), (195, 420)], width=6)
    line(d, [(70, 260), (320, 260)], width=6)
    rrect(d, 770, 442, 985, 464, 10, (150, 96, 62))
    for x, c in [(795, CORAL), (865, TEAL), (930, GOLD)]:
        rrect(d, x, 374, x + 44, 442, 10, c)
        rrect(d, x + 6, 360, x + 38, 378, 6, INK, outline=None)
    line(d, [(512, 0), (512, 62)], width=6)
    poly(d, [(452, 120), (572, 120), (535, 58), (489, 58)], CORAL)
    ell(d, 492, 108, 532, 148, GLOW, outline=None)

    # counter
    d.rectangle(box(0, 800, 1024, 1024), fill=(176, 118, 76))
    line(d, [(0, 800), (1024, 800)], width=7)
    for x in range(60, 1024, 170):
        line(d, [(x, 880), (x + 110, 880)], fill=(150, 96, 62), width=5)
    # flour sack tipped over, rolling pin, bowl
    poly(d, [(96, 800), (120, 690), (225, 690), (248, 800)], CREAM)
    rrect(d, 112, 668, 232, 700, 12, (222, 198, 160))
    ell(d, 140, 728, 205, 778, WHITE, outline=None)
    puff(d, 285, 790, 46)
    rrect(d, 760, 762, 950, 792, 15, (222, 176, 128))
    rrect(d, 726, 768, 766, 786, 8, (150, 96, 62), outline=None)
    rrect(d, 944, 768, 984, 786, 8, (150, 96, 62), outline=None)
    poly(d, [(800, 690), (940, 690), (905, 762), (835, 762)], TEAL)
    ell(d, 800, 672, 940, 706, MINT)

    # robot shadow + base wheel
    ell(d, 360, 905, 670, 962, (140, 90, 58), outline=None)
    ell(d, 468, 858, 560, 950, TEAL_D)
    ell(d, 496, 886, 532, 922, GLOW, outline=None)

    # arms raised, holding the board high
    line(d, [(408, 640), (318, 470), (330, 372)], fill=TEAL_D, width=44)
    line(d, [(620, 640), (712, 470), (700, 372)], fill=TEAL_D, width=44)
    ell(d, 292, 330, 368, 406, MINT)   # left mitten
    ell(d, 662, 330, 738, 406, MINT)   # right mitten

    # body + apron
    rrect(d, 392, 600, 636, 880, 90, MINT)
    poly(d, [(448, 640), (580, 640), (606, 862), (422, 862)], CORAL)
    line(d, [(448, 640), (514, 596), (580, 640)], fill=CORAL, width=16)
    rrect(d, 472, 756, 556, 826, 16, (244, 138, 116))
    puff(d, 514, 700, 34)              # flour splat on apron
    puff(d, 452, 820, 26)
    ell(d, 492, 668, 536, 712, GOLD)   # chest light / button

    # head
    ell(d, 330, 470, 382, 560, CORAL)  # ear caps
    ell(d, 646, 470, 698, 560, CORAL)
    rrect(d, 356, 392, 672, 640, 110, CREAM)
    line(d, [(514, 392), (514, 338)], width=9)
    ell(d, 488, 306, 540, 358, CORAL)  # antenna bobble
    rrect(d, 398, 442, 630, 592, 74, FACE, outline=None)
    # one glowing eye wide, one squinting with pride
    ell(d, 440, 482, 492, 540, GLOW, outline=None)
    ell(d, 456, 496, 476, 520, FACE, outline=None)
    d.arc(box(536, 486, 600, 536), start=15, end=165, fill=GLOW, width=sc(11))
    ell(d, 420, 548, 466, 578, PINK, outline=None)
    ell(d, 562, 548, 608, 578, PINK, outline=None)
    d.arc(box(478, 520, 552, 584), start=20, end=160, fill=WHITE, width=sc(10))
    puff(d, 420, 412, 40)              # flour dusted on head
    puff(d, 618, 428, 30)
    puff(d, 392, 560, 24)

    # board + hilariously lopsided loaf, leaning right, sagging
    rrect(d, 268, 318, 762, 352, 16, (222, 176, 128))
    loaf = [(330, 322), (338, 262), (392, 214), (478, 192), (576, 198),
            (668, 232), (716, 282), (742, 322), (700, 338), (620, 330),
            (540, 340), (452, 332), (380, 340)]
    poly(d, loaf, GOLD)
    # sagging drip on the heavy right side, drooping past the board
    ell(d, 664, 262, 752, 366, GOLD)
    line(d, [(676, 306), (706, 356), (740, 312)], fill=GOLD_D, width=6)
    # scored slashes
    for x, y in [(420, 248), (505, 232), (592, 244)]:
        line(d, [(x - 34, y + 14), (x + 34, y - 16)], fill=(255, 226, 168), width=13)
        line(d, [(x - 34, y + 20), (x + 34, y - 10)], fill=GOLD_D, width=5)
    puff(d, 470, 210, 30)              # flour on the crust
    puff(d, 640, 240, 24)
    # steam curls
    for x in (420, 540, 650):
        line(d, [(x, 168), (x - 16, 138), (x + 14, 112), (x - 6, 84)],
             fill=WHITE, width=11)

    # flour cloud + specks everywhere
    puff(d, 300, 430, 52)
    puff(d, 740, 440, 46)
    puff(d, 250, 620, 38)
    puff(d, 790, 640, 40)
    for _ in range(90):
        x, y, r = rng.uniform(40, 984), rng.uniform(60, 900), rng.uniform(3, 8)
        ell(d, x - r, y - r, x + r, y + r, WHITE, outline=None)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
