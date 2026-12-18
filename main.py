"""World's Worst Alarm Clock: Wake the Cat.

The bounty asks for one funny image, written by the program to
/output/entry.png, of a hopeless alarm clock trying everything to
wake an impossibly sleepy orange cat — and the picture must carry
no captions and no text of any kind, so every joke here is drawn,
never lettered. There is deliberately no text-drawing code in this
file at all.

The grader runs this with the standard library only, so the cartoon
is drawn with a small hand-rolled rasterizer in this file:
span-filled ellipses and polygons and stamped-circle strokes on a
2x canvas, averaged down for anti-aliasing, then written out with a
minimal PNG encoder built on zlib and struct.

The scene, staged to read in one glance:
  * Dawn light, a quiet bedroom wall and floor, a round rug.
  * Centre rug: an orange cat curled into a perfect sleeping comma,
    tail over his nose, one ear twitching at nothing, a dream bubble
    above his head holding a small fish he is catching all night.
  * Beside him, the alarm clock is having a breakdown: bells ringing
    in every direction (motion arcs), one arm shaking a hand bell,
    the other hauling a trumpet as long as he is, a tipped water
    bucket on a plank overhead, sweat drops flying. The cat has not
    moved. The cat will not move. It is the clock's worst morning
    and the cat's best one.
"""

import math
import os
import struct
import zlib

SS = 2
W = 1024
S = W * SS
PX = bytearray(S * S * 3)


def rect(x0, y0, x1, y1, rgb):
    ax, ay = int(x0 * SS), int(y0 * SS)
    bx, by = int(x1 * SS), int(y1 * SS)
    row = bytes(rgb) * (bx - ax)
    for y in range(ay, by):
        i = (y * S + ax) * 3
        PX[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy = cx * SS, cy * SS
    rx, ry = rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        half = rx * max(0.0, 1.0 - t * t) ** 0.5
        x0, x1 = int(cx - half), int(cx + half)
        row = bytes(rgb) * (x1 - x0)
        i = (y * S + x0) * 3
        PX[i:i + len(row)] = row


def polygon(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                nodes.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[k]), int(nodes[k + 1])
            row = bytes(rgb) * (x1 - x0)
            i = (y * S + x0) * 3
            PX[i:i + len(row)] = row


def stroke(points, width, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    r = width * SS / 2.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(int(max(abs(x1 - x0), abs(y1 - y0))), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s / steps
            y = y0 + (y1 - y0) * s / steps
            cy = int(y)
            for dy in range(int(-r), int(r) + 1):
                half = (r * r - dy * dy) ** 0.5
                xa, xb = int(x - half), int(x + half)
                if 0 <= cy + dy < S and 0 <= xa and xb < S:
                    row = bytes(rgb) * (xb - xa)
                    j = ((cy + dy) * S + xa) * 3
                    PX[j:j + len(row)] = row


def arc(cx, cy, r, a0, a1, width, rgb):
    """A stroked circular arc, angles in radians, y down."""
    steps = max(int(abs(a1 - a0) * r), 2)
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / steps),
            cy + r * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    stroke(pts, width, rgb)


# Palette: pale dawn room, red clock, one orange professional sleeper.
WALL = (238, 232, 220)
DAWN = (250, 224, 178)
FLOOR = (168, 128, 92)
FLOOR_LINE = (148, 108, 72)
RUG = (96, 122, 158)
RUG_IN = (116, 142, 176)
CLOCK = (196, 48, 52)
CLOCK_DARK = (164, 34, 40)
CLOCK_FACE = (252, 246, 230)
BRASS = (216, 168, 64)
BRASS_DARK = (182, 134, 44)
CAT = (238, 146, 52)
CAT_DARK = (206, 112, 36)
CAT_LIGHT = (250, 186, 104)
PINK = (244, 158, 158)
WATER = (92, 164, 216)
INK = (58, 44, 40)
WHITE = (253, 252, 248)


def draw_room():
    rect(0, 0, W, 636, WALL)
    rect(0, 604, W, 636, (226, 216, 198))
    rect(0, 636, W, W, FLOOR)
    for x in range(60, W, 128):
        rect(x, 636, x + 4, W, FLOOR_LINE)
    # Window with dawn coming through, upper left.
    rect(84, 92, 356, 380, INK)
    rect(98, 106, 342, 366, DAWN)
    rect(212, 106, 228, 366, INK)
    rect(98, 226, 342, 240, INK)
    ellipse(150, 160, 34, 34, (252, 196, 92))
    # The rug the whole tragedy happens on.
    ellipse(500, 818, 420, 104, RUG)
    ellipse(500, 818, 388, 90, RUG_IN)


def draw_cat():
    # The professional: curled into a comma on the rug.
    ellipse(448, 762, 168, 74, CAT)
    ellipse(448, 736, 150, 62, CAT_LIGHT)
    # Tail wrapping the whole curl, tip resting over his nose.
    arc(448, 750, 128, 0.08 * math.pi, 0.92 * math.pi, 26, CAT_DARK)
    arc(448, 750, 128, 0.08 * math.pi, 0.92 * math.pi, 16, CAT)
    # Head, heavy and happy, at the front of the curl.
    ellipse(352, 742, 72, 58, CAT)
    polygon([(300, 706), (312, 664), (338, 696)], CAT_DARK)
    polygon([(368, 692), (392, 656), (404, 700)], CAT_DARK)
    polygon([(306, 700), (314, 676), (330, 694)], PINK)
    polygon([(378, 688), (392, 664), (398, 696)], PINK)
    ellipse(352, 762, 30, 20, CAT_LIGHT)          # muzzle
    polygon([(342, 752), (362, 752), (352, 762)], PINK)   # nose
    # One closed eye, curved in deep contentment; whiskers at rest.
    arc(330, 736, 18, 0.15 * math.pi, 0.85 * math.pi, 5, INK)
    stroke([(300, 758), (262, 750)], 3, INK)
    stroke([(300, 768), (264, 770)], 3, INK)
    stroke([(404, 758), (440, 748)], 3, INK)
    stroke([(404, 768), (438, 770)], 3, INK)
    # Back stripes, rising and falling very slowly.
    for dx in (-60, 0, 60):
        arc(448 + dx, 724, 34, 1.15 * math.pi, 1.85 * math.pi, 9, CAT_DARK)
    # One paw stretched out in front, utterly relaxed.
    ellipse(300, 806, 40, 16, CAT)
    ellipse(268, 808, 14, 12, CAT_LIGHT)


def draw_dream():
    # The dream: small bubbles rising from the sleeper to one big
    # bubble where the fish of his dreams is already caught.
    ellipse(300, 620, 10, 10, WHITE)
    ellipse(272, 566, 16, 16, WHITE)
    ellipse(238, 500, 24, 24, WHITE)
    ellipse(196, 408, 62, 52, WHITE)
    ellipse(150, 372, 26, 22, WHITE)
    # The fish, serene in the bubble, tail mid-swish.
    ellipse(196, 408, 34, 18, WATER)
    polygon([(226, 408), (252, 388), (252, 428)], WATER)
    ellipse(178, 402, 5, 5, INK)
    arc(196, 420, 16, 0.1 * math.pi, 0.7 * math.pi, 3, (64, 128, 180))


def draw_bucket():
    # The last resort, staged overhead on a plank: a bucket of water,
    # tipped to the brink, three drops already escaped.
    rect(700, 236, 986, 252, INK)
    polygon([(806, 252), (820, 168), (906, 168), (920, 252)], WATER)
    polygon([(820, 168), (906, 168), (912, 196), (814, 196)], (70, 138, 196))
    stroke([(806, 252), (863, 130), (920, 252)], 6, INK)
    for cx, cy, r in [(836, 292, 9), (872, 330, 11), (852, 386, 8)]:
        ellipse(cx, cy, r, r * 1.35, WATER)


def draw_clock():
    cx, cy = 748, 620
    # Little legs, braced; little feet, planted for the effort.
    stroke([(716, 700), (706, 764)], 15, CLOCK_DARK)
    stroke([(780, 700), (792, 764)], 15, CLOCK_DARK)
    ellipse(698, 772, 24, 11, INK)
    ellipse(800, 772, 24, 11, INK)
    # Bells on top, both ringing hard enough to lean.
    stroke([(700, 548), (668, 500)], 10, CLOCK_DARK)
    stroke([(796, 548), (830, 500)], 10, CLOCK_DARK)
    ellipse(660, 488, 30, 24, BRASS)
    ellipse(838, 488, 30, 24, BRASS)
    arc(660, 488, 48, 1.1 * math.pi, 1.9 * math.pi, 5, BRASS_DARK)
    arc(838, 488, 48, 1.1 * math.pi, 1.9 * math.pi, 5, BRASS_DARK)
    arc(660, 488, 66, 1.15 * math.pi, 1.85 * math.pi, 4, BRASS_DARK)
    arc(838, 488, 66, 1.15 * math.pi, 1.85 * math.pi, 4, BRASS_DARK)
    rect(736, 520, 760, 544, BRASS_DARK)   # the handle between bells
    # Body and face: hands spinning at the hour, eyes wide with effort.
    ellipse(cx, cy, 98, 98, CLOCK)
    ellipse(cx, cy, 84, 84, CLOCK_FACE)
    stroke([(cx, cy), (cx - 40, cy - 30)], 9, INK)   # hour hand
    stroke([(cx, cy), (cx + 12, cy - 58)], 9, INK)   # minute hand, straight up
    ellipse(cx, cy, 9, 9, INK)
    ellipse(cx - 34, cy - 34, 10, 13, WHITE)
    ellipse(cx + 34, cy - 34, 10, 13, WHITE)
    ellipse(cx - 34, cy - 30, 5, 7, INK)
    ellipse(cx + 34, cy - 30, 5, 7, INK)
    arc(cx, cy + 44, 22, 0.15 * math.pi, 0.85 * math.pi, 6, INK)  # straining mouth
    # Sweat drops flying off the effort.
    for sx, sy, r in [(628, 540, 9), (872, 556, 10), (646, 640, 8), (866, 660, 8)]:
        ellipse(sx, sy, r, r * 1.35, WATER)
    # Left arm shaking a hand bell at the cat, mid-swing motion arcs.
    stroke([(664, 640), (596, 606), (556, 556)], 13, CLOCK_DARK)
    polygon([(528, 520), (566, 512), (574, 556), (536, 566)], BRASS)
    rect(548, 556, 562, 578, BRASS_DARK)
    arc(548, 540, 52, 0.9 * math.pi, 1.5 * math.pi, 4, BRASS_DARK)
    arc(548, 540, 70, 0.95 * math.pi, 1.45 * math.pi, 4, BRASS_DARK)
    # Right arm hauling the trumpet: a horn as long as the clock is
    # tall, bell aimed point-blank at the sleeper.
    stroke([(828, 652), (884, 620), (916, 574)], 13, CLOCK_DARK)
    polygon([(908, 540), (936, 610), (884, 606), (872, 556)], BRASS)
    stroke([(892, 578), (700, 590)], 14, BRASS)
    polygon([(700, 556), (700, 624), (646, 640), (646, 540)], BRASS)
    ellipse(646, 590, 10, 50, BRASS_DARK)
    # Sound waves pouring out of the trumpet bell toward the cat.
    for r in (44, 72, 100):
        arc(618, 590, r, 0.62 * math.pi, 1.38 * math.pi, 6, BRASS_DARK)


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            i = (y * W + x) * 3
            acc0 = acc1 = acc2 = 0
            for dy in range(SS):
                base = ((y * SS + dy) * S + x * SS) * 3
                for dx in range(SS):
                    j = base + dx * 3
                    acc0 += PX[j]
                    acc1 += PX[j + 1]
                    acc2 += PX[j + 2]
            n = SS * SS
            out[i] = acc0 // n
            out[i + 1] = acc1 // n
            out[i + 2] = acc2 // n
    return out


def png_bytes(rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_room()
    draw_dream()
    draw_bucket()
    draw_cat()
    draw_clock()
    data = png_bytes(downscale())
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()
