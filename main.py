"""Loaf achieved: a flour-dusted robot hoists its lopsided sourdough.

Pure standard library PNG (zlib), no PIL: the grader has no Pillow.
"""

import math
import os
import random
import struct
import zlib

S = 2
W = 1024 * S
INK = (66, 42, 34)
WALL = (246, 231, 205)
FLOOR = (196, 146, 102)
SOFA = (58, 128, 124)
SOFA_D = (40, 98, 96)
SOFA_L = (92, 162, 154)
GOLD = (232, 170, 86)
GOLD_D = (196, 128, 58)
CREAM = (252, 238, 210)
WHITE = (255, 253, 248)
CORAL = (226, 104, 84)
PINK = (238, 150, 140)


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(WALL) * (W * W))

    def row(self, y, x0, x1, color):
        y = int(round(y * S))
        if not 0 <= y < W:
            return
        a = max(0, int(round(x0 * S)))
        b = min(W, int(round(x1 * S)))
        if b > a:
            i = (y * W + a) * 3
            self.px[i:i + (b - a) * 3] = bytes(color) * (b - a)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * S), int(y1 * S)):
            self.row(y / S, x0, x1, color)

    def ellipse(self, x0, y0, x1, y1, color, outline=INK, width=5):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        for yi in range(int(y0 * S), int(y1 * S) + 1):
            y = yi / S
            t = 1 - ((y - cy) / ry) ** 2
            if t < 0:
                continue
            dx = rx * math.sqrt(t)
            self.row(y, cx - dx, cx + dx, color)
        if outline:
            self.arc(cx, cy, rx, ry, 0, 360, outline, width)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, color, outline=None)

    def arc(self, cx, cy, rx, ry, start, end, color, width=6):
        steps = max(24, int(abs(end - start) * max(rx, ry) / 40))
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            self.disc(cx + rx * math.cos(a), cy + ry * math.sin(a),
                      width / 2, color)

    def line(self, pts, color=INK, width=6):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            steps = max(2, int(math.hypot(bx - ax, by - ay) * S / 3))
            for i in range(steps + 1):
                t = i / steps
                self.disc(ax + (bx - ax) * t, ay + (by - ay) * t,
                          width / 2, color)

    def rrect(self, x0, y0, x1, y1, r, color, outline=INK, width=5):
        for yi in range(int(y0 * S), int(y1 * S) + 1):
            y = yi / S
            dy = max(y0 + r - y, y - (y1 - r), 0)
            inset = r - math.sqrt(max(0, r * r - dy * dy)) if dy else 0
            self.row(y, x0 + inset, x1 - inset, color)
        if outline:
            self.line([(x0 + r, y0), (x1 - r, y0)], outline, width)
            self.line([(x0 + r, y1), (x1 - r, y1)], outline, width)
            self.line([(x0, y0 + r), (x0, y1 - r)], outline, width)
            self.line([(x1, y0 + r), (x1, y1 - r)], outline, width)
            for cx, cy, a0 in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270),
                               (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
                self.arc(cx, cy, r, r, a0, a0 + 90, outline, width)

    def poly(self, pts, color, outline=INK, width=5):
        ys = [p[1] for p in pts]
        for yi in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yi / S
            hits = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    hits.append(ax + (bx - ax) * (y - ay) / (by - ay))
            hits.sort()
            for a, b in zip(hits[::2], hits[1::2]):
                self.row(y, a, b, color)
        if outline:
            self.line(pts + [pts[0]], outline, width)

    def fluff(self, cx, cy, r):
        for dx, dy, rr in [(-0.6, 0.2, 0.6), (0, -0.3, 0.78),
                           (0.6, 0.2, 0.6), (0, 0.35, 0.68)]:
            self.ellipse(cx + dx * r - rr * r, cy + dy * r - rr * r,
                         cx + dx * r + rr * r, cy + dy * r + rr * r,
                         WHITE, outline=None)

    def png(self):
        # shrink 2048 -> 1024 by averaging each 2x2 block
        out = bytearray()
        px, stride = self.px, W * 3
        for y in range(1024):
            out.append(0)
            r0 = (2 * y) * stride
            r1 = r0 + stride
            for x in range(1024):
                i = r0 + 6 * x
                j = r1 + 6 * x
                out += bytes(((px[i + k] + px[i + 3 + k] +
                               px[j + k] + px[j + 3 + k]) // 4)
                             for k in range(3))

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(out), 6)) +
                chunk(b"IEND", b""))



METAL=(148,178,184); METAL_D=(96,128,136); METAL_L=(196,220,224)
BREAD=(214,150,84); BREAD_D=(172,108,54); CRUST=(240,196,132)

def draw():
    d=Canvas(); rng=random.Random(7)
    d.rect(0,820,1024,1024,FLOOR); d.line([(0,820),(1024,820)],width=7)
    d.ellipse(180,884,860,1000,CORAL)
    # window + shelf with jars
    d.rrect(96,110,360,380,24,CREAM); d.line([(228,110),(228,380)],width=7); d.line([(96,245),(360,245)],width=7)
    d.ellipse(150,150,220,220,GOLD,outline=None)
    d.rrect(700,300,940,330,10,(150,104,70))
    for x,c in [(730,CORAL),(800,SOFA_L),(870,GOLD)]:
        d.rrect(x,238,x+46,302,12,c)
    # table
    d.rrect(140,760,884,806,16,(150,104,70))
    for x in (190,790): d.rrect(x,806,x+36,920,8,INK,outline=None)
    # flour sack spilled
    d.poly([(180,760),(210,660),(320,660),(350,760)],CREAM)
    d.ellipse(214,700,316,756,WHITE,outline=None)
    d.fluff(400,760,44); d.fluff(150,790,36)
    # robot body
    d.rrect(392,470,664,790,60,METAL)
    d.rrect(440,560,616,720,36,METAL_L)
    d.ellipse(492,596,564,668,CORAL)  # heart light
    for x in (470,528,586): d.ellipse(x,706,x+26,732,GOLD,outline=None)
    # arms raised holding the loaf overhead
    d.line([(420,540),(330,380)],color=METAL_D,width=52)
    d.line([(636,540),(726,380)],color=METAL_D,width=52)
    d.ellipse(292,338,368,414,METAL)
    d.ellipse(688,338,764,414,METAL)
    # head
    d.rrect(402,250,654,500,70,METAL)
    d.line([(528,250),(528,176)],width=12); d.ellipse(498,132,558,192,CORAL)
    d.rrect(356,340,402,440,20,METAL_D); d.rrect(654,340,700,440,20,METAL_D)
    d.rrect(440,310,616,452,44,(38,58,64))
    # proud closed happy eyes + grin
    d.arc(492,368,30,24,180,350,WHITE,width=10)
    d.arc(564,368,30,24,180,350,WHITE,width=10)
    d.arc(528,404,34,26,15,165,WHITE,width=9)
    d.ellipse(452,398,492,430,PINK,outline=None)
    d.ellipse(564,398,604,430,PINK,outline=None)
    # the lopsided sourdough, hoisted high, flour dusted
    d.ellipse(330,120,730,330,BREAD)
    d.ellipse(380,150,680,300,CRUST,outline=None)
    for pts in [[(420,210),(500,180),(580,205)],[(450,258),(540,232),(630,252)]]:
        d.line(pts,color=BREAD_D,width=13)
    for cx,cy,r in [(430,150,40),(560,128,46),(660,170,36),(512,300,34)]:
        d.fluff(cx,cy,r)
    # flour in the air
    for _ in range(80):
        x,y,r=rng.uniform(30,994),rng.uniform(40,820),rng.uniform(4,10)
        d.ellipse(x-r,y-r,x+r,y+r,WHITE,outline=None)
    return d

def main():
    out_dir="/output"
    try: os.makedirs(out_dir,exist_ok=True)
    except OSError:
        out_dir="output"; os.makedirs(out_dir,exist_ok=True)
    with open(os.path.join(out_dir,"entry.png"),"wb") as f:
        f.write(draw().png())

if __name__=="__main__":
    main()
