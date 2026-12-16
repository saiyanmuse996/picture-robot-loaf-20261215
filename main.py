"""A flour-dusted kitchen robot hoists its first, lopsided sourdough.

Pure standard library: a tiny raster canvas plus a hand-rolled PNG writer.
One glowing eye squints with pride while the loaf leans like it may slide
clean off the board.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = int(rx * math.sqrt(1 - t * t))
        for x in range(cx - half, cx + half + 1):
            put(x, y, rgb)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, rgb)


def line(x0, y0, x1, y1, width, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        ellipse(int(x0 + (x1 - x0) * s / steps),
                int(y0 + (y1 - y0) * s / steps), width, width, rgb)


def dust(cx, cy, r):
    for dx, dy, rr in ((0, 0, r), (-r, r // 3, r * 2 // 3),
                       (r, r // 3, r * 2 // 3), (0, -r // 2, r * 2 // 3)):
        ellipse(cx + dx, cy + dy, rr, rr, (253, 250, 242))


INK = (62, 48, 42)
MINT = (127, 181, 168)
MINT_DARK = (88, 140, 130)
SHELL = (238, 228, 208)
CRUST = (196, 123, 51)
CRUST_LIGHT = (226, 164, 92)


def draw():
    # Warm kitchen: tiled wall, window glow, shelf of jars.
    rect(0, 0, W, 800, (247, 231, 205))
    for y in range(80, 800, 80):
        line(0, y, W, y, 2, (232, 210, 178))
    for x in range(64, W, 128):
        line(x, 0, x, 800, 2, (236, 216, 186))
    rrect(70, 80, 320, 380, 90, (150, 104, 66))
    rrect(88, 98, 302, 362, 78, (255, 226, 160))
    ellipse(195, 200, 62, 62, (255, 196, 92))
    line(195, 98, 195, 362, 7, (150, 104, 66))
    line(88, 240, 302, 240, 7, (150, 104, 66))
    rrect(720, 170, 960, 196, 8, (150, 104, 66))
    for cx, rgb in ((770, (196, 96, 74)), (845, (96, 150, 140)),
                    (915, (226, 164, 92))):
        rrect(cx - 30, 96, cx + 30, 170, 12, rgb)
        rect(cx - 34, 84, cx + 34, 100, (120, 82, 54))
    # Counter the robot stands behind, flour already everywhere.
    rect(0, 800, W, H, (166, 112, 70))
    rect(0, 800, W, 838, (196, 140, 92))
    for cx, cy, r in ((180, 880, 42), (850, 900, 48), (512, 950, 36),
                      (330, 930, 28), (700, 860, 26)):
        dust(cx, cy, r)
    # Spilled flour bag, bottom left: the scene of the crime.
    poly([(96, 980), (120, 830), (240, 830), (268, 980)], (214, 188, 150))
    poly([(120, 830), (240, 830), (228, 884), (132, 884)], (188, 158, 118))
    ellipse(180, 922, 44, 34, (253, 250, 242))
    dust(300, 972, 34)
    # Rolling pin, bottom right.
    line(760, 952, 930, 900, 26, (214, 170, 118))
    line(724, 964, 762, 952, 13, (150, 104, 66))
    line(928, 900, 966, 888, 13, (150, 104, 66))
    # Legs and proud little feet below the counter line.
    rrect(420, 760, 478, 880, 24, MINT_DARK)
    rrect(546, 760, 604, 880, 24, MINT_DARK)
    ellipse(446, 892, 58, 26, INK)
    ellipse(578, 892, 58, 26, INK)
    # Body in a flour-dusted apron.
    rrect(352, 520, 672, 820, 90, INK)
    rrect(364, 532, 660, 808, 82, MINT)
    poly([(420, 560), (604, 560), (648, 800), (376, 800)], (253, 248, 236))
    line(420, 560, 376, 800, 5, (216, 204, 184))
    line(604, 560, 648, 800, 5, (216, 204, 184))
    rrect(462, 690, 562, 770, 16, (240, 230, 210))
    line(462, 716, 562, 716, 4, (216, 204, 184))
    for cx, cy in ((512, 600), (512, 648)):
        ellipse(cx, cy, 13, 13, (196, 96, 74))
    for cx, cy, r in ((440, 640, 20), (590, 730, 24), (500, 790, 18),
                      (620, 610, 15), (410, 750, 16)):
        dust(cx, cy, r)
    # Arms hoisting the board overhead, clear of the face.
    line(386, 590, 292, 254, 38, INK)
    line(386, 590, 292, 254, 29, MINT)
    line(638, 590, 732, 254, 38, INK)
    line(638, 590, 732, 254, 29, MINT)
    ellipse(288, 246, 40, 34, INK)
    ellipse(288, 246, 31, 26, SHELL)
    ellipse(736, 246, 40, 34, INK)
    ellipse(736, 246, 31, 26, SHELL)
    # Head: cream shell and dark face screen under the board.
    ellipse(322, 372, 36, 58, INK)
    ellipse(322, 372, 27, 49, MINT_DARK)
    ellipse(702, 372, 36, 58, INK)
    ellipse(702, 372, 27, 49, MINT_DARK)
    ellipse(512, 372, 196, 168, INK)
    ellipse(512, 372, 185, 157, SHELL)
    ellipse(512, 386, 152, 124, (44, 74, 78))
    # One big glowing eye squinting with pride, one happy arc.
    ellipse(452, 368, 52, 58, (255, 226, 150))
    ellipse(452, 378, 30, 38, (255, 196, 92))
    ellipse(452, 384, 15, 20, INK)
    ellipse(446, 372, 6, 8, (255, 255, 255))
    poly([(398, 330), (506, 330), (506, 362), (398, 378)], (44, 74, 78))
    line(398, 372, 506, 356, 8, INK)
    line(548, 386, 584, 356, 10, (255, 226, 150))
    line(584, 356, 620, 386, 10, (255, 226, 150))
    # Rosy cheeks and a small, satisfied smile.
    ellipse(404, 448, 34, 20, (244, 164, 138))
    ellipse(620, 448, 34, 20, (244, 164, 138))
    line(478, 456, 512, 476, 8, (255, 226, 150))
    line(512, 476, 546, 456, 8, (255, 226, 150))
    # Flour dusted over the shell where the board does not cover it.
    dust(386, 296, 20)
    dust(638, 296, 20)
    dust(356, 340, 16)
    dust(668, 346, 16)
    # The board overhead, and on it the gloriously lopsided loaf.
    rrect(238, 204, 786, 250, 20, INK)
    rrect(248, 212, 776, 242, 16, (196, 140, 92))
    line(280, 227, 744, 227, 4, (166, 112, 70))
    # Loaf body leaning hard to the right, one end sagging off.
    ellipse(500, 132, 238, 100, INK)
    ellipse(500, 132, 227, 91, CRUST)
    ellipse(452, 104, 180, 70, CRUST_LIGHT)
    ellipse(716, 176, 84, 68, INK)
    ellipse(716, 176, 74, 58, CRUST)
    ellipse(700, 154, 52, 38, CRUST_LIGHT)
    ellipse(292, 160, 62, 54, CRUST)
    # Score slashes opening like a grin.
    for cx, cy in ((390, 98), (500, 80), (606, 98)):
        line(cx - 44, cy + 18, cx + 44, cy - 18, 13, (250, 228, 188))
    # Flour still on the crust, and a cloud of it in the air.
    dust(420, 70, 20)
    dust(580, 58, 16)
    dust(700, 122, 15)
    for cx, cy, r in ((196, 300, 20), (836, 320, 24), (180, 460, 18),
                      (850, 470, 20), (250, 120, 15), (800, 110, 16)):
        dust(cx, cy, r)
    # A wheat sprig for ceremony.
    line(846, 640, 886, 520, 6, (196, 150, 74))
    for i in range(5):
        ellipse(862 + i * 6, 620 - i * 26, 16, 26, (226, 178, 96))
        ellipse(894 - i * 2, 606 - i * 26, 16, 26, (214, 164, 84))


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as handle:
            handle.write(data)
    except OSError:
        with open("entry.png", "wb") as handle:
            handle.write(data)


if __name__ == "__main__":
    main()
