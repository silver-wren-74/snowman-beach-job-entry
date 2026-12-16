#!/usr/bin/env python3
"""Snowman on his first beach job: the melting ice-cream seller.

Pure-stdlib editorial-cartoon rasteriser (2x supersample, box downsample).
Scene, judged in order: on-subject snowman seller > joke at a glance
(brave grin, thumbs-up, body slumping into a puddle under a blazing sun,
one tiny umbrella) > charm of face/pose > rich colour and craft.
Writes a 1024x1024 PNG to /output/entry.png.
"""
import math, os, struct, zlib

SS = 2
W = H = 1024
SW = SH = W * SS
buf = bytearray(SW * SH * 3)

INK = (43, 45, 66)
SKY_T = (64, 170, 235); SKY_B = (178, 231, 250)
SEA = (18, 144, 178); SEA_D = (10, 110, 150); FOAM = (240, 252, 255)
SAND = (250, 214, 140); SAND_D = (238, 192, 106)
SUN = (255, 205, 48); SUN_L = (255, 231, 130)
SNOW = (255, 255, 255); SNOW_S = (205, 228, 245); SNOW_D = (168, 205, 235)
CARROT = (245, 124, 32); CARROT_D = (214, 92, 18)
RED = (226, 54, 64); RED_D = (188, 36, 50)
TEAL = (16, 150, 150); TEAL_D = (10, 116, 122)
PINK = (255, 150, 165); MINT = (140, 230, 190); CHOCO = (120, 72, 44)
CREAM = (255, 243, 214); CONE = (216, 154, 84); CONE_D = (176, 116, 54)
WOOD = (146, 96, 58); WOOD_D = (112, 70, 40)
YELLOW = (255, 196, 44)

def _span(y, x0, x1, c):
    if y < 0 or y >= SH: return
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0: return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

def rect(x, y, w, h, c):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, c)

def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = (yy / SS - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), c)

def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)

def poly(pts, c):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(max(0, int(min(ys))), min(SH - 1, int(max(ys))) + 1):
        nodes = []; n = len(p)
        for i in range(n):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, int(nodes[i]), int(nodes[i + 1]), c)

def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)

def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)

def drip(x, y, length, w, c=SNOW):
    """A melting drip: rounded column with a droplet at the tip."""
    rect(x - w / 2, y, w, length, c)
    circle(x, y + length, w * 0.72, c)
    circle(x, y, w / 2, c)

def cone_icecream(cx, cy, s, scoop):
    """Ice-cream cone with point down; scoop centre at (cx, cy)."""
    poly([(cx - 34 * s, cy + 18 * s), (cx + 34 * s, cy + 18 * s), (cx, cy + 118 * s)], CONE)
    for i in range(-2, 3):
        line(cx + i * 13 * s, cy + 22 * s, cx + i * 4 * s, cy + 92 * s, 3.5 * s, CONE_D)
    circle(cx, cy, 42 * s, scoop)
    circle(cx - 30 * s, cy + 16 * s, 24 * s, scoop)
    circle(cx + 30 * s, cy + 16 * s, 24 * s, scoop)
    drip(cx - 22 * s, cy + 26 * s, 26 * s, 13 * s, scoop)
    circle(cx - 14 * s, cy - 16 * s, 11 * s, (255, 255, 255))

# ---------- sky, sun, sea, sand ----------
for y in range(0, 560):
    t = y / 560
    c = tuple(int(SKY_T[i] + (SKY_B[i] - SKY_T[i]) * t) for i in range(3))
    rect(0, y, W, 1, c)
# blazing sun, top right, with long rays aimed at the snowman
for k in range(12):
    a = k * math.pi / 6 + 0.25
    line(858 + 118 * math.cos(a), 138 + 118 * math.sin(a),
         858 + 168 * math.cos(a), 138 + 168 * math.sin(a), 15, SUN)
circle(858, 138, 104, SUN); circle(858, 138, 84, SUN_L)
circle(826, 122, 10, INK); circle(892, 122, 10, INK)
arc(858, 140, 34, 0.25, math.pi - 0.25, 9, INK)          # sun grins
circle(800, 152, 15, (255, 170, 90)); circle(918, 152, 15, (255, 170, 90))
# heat shimmer squiggles drifting down toward the snowman
for x, y in [(700, 300), (770, 380), (640, 420)]:
    for i in range(28):
        circle(x + 14 * math.sin(i / 4.5), y + i * 3.2, 4.5, (255, 190, 80))
# clouds
for cx, cy, s in [(170, 130, 1.0), (470, 86, 0.75), (640, 180, 0.6)]:
    for dx, dy, r in [(-70, 14, 44), (0, -12, 58), (72, 14, 46), (0, 22, 52)]:
        circle(cx + dx * s, cy + dy * s, r * s, (255, 255, 255))
# gulls
for x, y, s in [(300, 210, 1.0), (392, 168, 0.7), (120, 300, 0.8)]:
    arc(x - 22 * s, y, 24 * s, math.pi * 1.12, math.pi * 1.88, 6, INK)
    arc(x + 22 * s, y, 24 * s, math.pi * 1.12, math.pi * 1.88, 6, INK)
# sea with foam scallops, then sand
rect(0, 470, W, 120, SEA)
for i, x in enumerate(range(-20, 1060, 64)):
    ellipse(x, 486 + (i % 2) * 34, 34, 9, FOAM)
    ellipse(x + 30, 540 + (i % 2) * 26, 30, 8, SEA_D)
rect(0, 590, W, 434, SAND)
ellipse(512, 592, 640, 34, FOAM)
for x, y in [(90, 700), (180, 880), (920, 760), (860, 940), (120, 970), (960, 660)]:
    ellipse(x, y, 46, 10, SAND_D)

# ---------- ice-cream cart (left) ----------
ellipse(196, 912, 168, 26, SAND_D)                        # shadow
rect(70, 690, 252, 168, TEAL)                             # cart body
rect(70, 690, 252, 26, TEAL_D)
for i in range(6):                                        # striped awning
    poly([(44 + i * 52, 640), (96 + i * 52, 640), (92 + i * 52, 572), (48 + i * 52, 572)],
         RED if i % 2 == 0 else CREAM)
    ellipse(70 + i * 52, 640, 26, 14, RED if i % 2 == 0 else CREAM)
line(72, 566, 72, 690, 9, WOOD_D); line(320, 566, 320, 690, 9, WOOD_D)
# tubs of flavours on the counter, melting over the edge
for i, c in enumerate([PINK, MINT, CHOCO, CREAM]):
    x = 96 + i * 58
    rect(x, 648, 48, 44, (235, 240, 245))
    ellipse(x + 24, 650, 25, 12, c)
    drip(x + 10, 652, 22, 9, c)
circle(128, 896, 42, INK); circle(128, 896, 20, CREAM)    # wheels
circle(272, 896, 42, INK); circle(272, 896, 20, CREAM)
cone_icecream(196, 786, 0.85, PINK)                       # big cone emblem
line(322, 760, 392, 800, 12, WOOD_D)                      # push handle

# ---------- the snowman seller (centre-right, slumping) ----------
ellipse(640, 946, 252, 40, SNOW_S)                        # melt puddle
ellipse(640, 940, 196, 30, SNOW)
ellipse(470, 962, 62, 15, SNOW); ellipse(818, 958, 70, 16, SNOW)
# lower body: wide, sagging, sliding sideways as it melts
ellipse(648, 806, 196, 148, SNOW)
ellipse(648, 806, 196, 148, SNOW)
ellipse(726, 838, 120, 104, SNOW_S)                       # shaded sag
ellipse(628, 788, 168, 132, SNOW)
for x, ln in [(500, 66), (560, 92), (742, 80), (796, 54)]:
    drip(x, 862, ln, 26)
# middle body leaning bravely upright
ellipse(622, 606, 138, 122, SNOW)
ellipse(686, 636, 84, 88, SNOW_S)
ellipse(606, 592, 118, 108, SNOW)
for x, ln in [(512, 58), (716, 70)]:
    drip(x, 668, ln, 22)
# striped seller apron on the middle body
poly([(548, 560), (692, 560), (716, 712), (526, 712)], RED)
for i in range(4):
    poly([(562 + i * 36, 560), (580 + i * 36, 560), (590 + i * 36, 712), (560 + i * 36, 712)], CREAM)
rect(540, 548, 160, 20, RED_D)
for k in range(10):                                       # first-day star badge
    a = -math.pi / 2 + k * math.pi / 5
    r = 24 if k % 2 == 0 else 11
    if k == 0: star = []
    star.append((620 + r * math.cos(a), 640 + r * math.sin(a)))
poly(star, YELLOW); circle(620, 640, 7, RED)
# coal buttons peeking below the apron
circle(640, 756, 13, INK); circle(648, 806, 13, INK)
# stick arms: left arm presents a cone, right arm gives a thumbs-up
line(512, 596, 408, 508, 15, WOOD_D)
line(408, 508, 372, 478, 11, WOOD_D); line(408, 508, 398, 462, 11, WOOD_D)
cone_icecream(372, 408, 1.05, MINT)
line(728, 588, 828, 470, 15, WOOD_D)
line(828, 470, 862, 436, 11, WOOD_D); line(828, 470, 856, 478, 11, WOOD_D)
line(828, 470, 818, 424, 12, WOOD_D)                       # thumb up!
# head: tilted, brave grin, carrot nose drooping in the heat
ellipse(606, 404, 112, 104, SNOW)
ellipse(662, 434, 62, 66, SNOW_S)
ellipse(592, 392, 96, 92, SNOW)
for x, ln in [(516, 62), (556, 40), (688, 52)]:
    drip(x, 452, ln, 20)
circle(560, 380, 13, INK); circle(636, 372, 13, INK)      # coal eyes
circle(564, 375, 4.5, SNOW); circle(640, 367, 4.5, SNOW)
arc(560, 356, 22, math.pi * 1.15, math.pi * 1.8, 8, INK)  # determined brows
arc(638, 348, 22, math.pi * 1.2, math.pi * 1.85, 8, INK)
poly([(594, 398), (726, 448), (590, 432)], CARROT)        # drooping carrot
line(636, 414, 646, 432, 5, CARROT_D); line(676, 428, 684, 442, 5, CARROT_D)
arc(588, 436, 46, 0.35, math.pi - 0.55, 10, INK)          # brave wide grin
circle(522, 434, 21, PINK); circle(676, 424, 19, PINK)    # hot rosy cheeks
# sweat / melt drops flying off
for x, y, r in [(478, 356, 13), (452, 410, 10), (720, 330, 12), (748, 396, 9)]:
    circle(x, y, r, (120, 200, 245))
    poly([(x - r * 0.8, y - r * 0.4), (x + r * 0.8, y - r * 0.4), (x, y - r * 2.1)], (120, 200, 245))
# tiny paper seller hat, far too small, sliding off
poly([(548, 322), (656, 296), (640, 252), (566, 272)], CREAM)
poly([(548, 322), (656, 296), (650, 276), (556, 300)], RED)
drip(640, 300, 34, 14)
# comically small beach umbrella stuck in his head, shading nothing
line(668, 300, 736, 176, 8, WOOD_D)
for i in range(5):
    a0 = math.pi + i * math.pi / 5
    pts = [(736, 176)]
    for k in range(7):
        a = a0 + k * (math.pi / 5) / 6
        pts.append((736 + 96 * math.cos(a), 176 + 96 * math.sin(a)))
    poly(pts, RED if i % 2 == 0 else CREAM)
circle(736, 168, 9, RED_D)

# ---------- beach props ----------
circle(936, 884, 56, CREAM)                               # beach ball
for a0, c in [(-math.pi / 2, RED), (math.pi / 6, YELLOW), (5 * math.pi / 6, TEAL)]:
    pts = [(936, 884)] + [(936 + 56 * math.cos(a0 + k * (2 * math.pi / 3) / 12),
                           884 + 56 * math.sin(a0 + k * (2 * math.pi / 3) / 12)) for k in range(13)]
    poly(pts, c)
circle(936, 884, 13, CREAM)
poly([(96, 952), (168, 952), (156, 1010), (108, 1010)], TEAL)   # bucket
ellipse(132, 952, 38, 11, TEAL_D)
arc(132, 950, 34, math.pi, 2 * math.pi, 7, YELLOW)
# starfish + shells on the sand
for cx, cy in [(880, 986), (356, 968)]:
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        line(cx, cy, cx + 30 * math.cos(a), cy + 30 * math.sin(a), 17, (255, 150, 80))
    circle(cx, cy, 12, (255, 170, 100))

# ---------- downsample + PNG ----------
out = bytearray(W * H * 3)
for y in range(H):
    for x in range(W):
        r = g = b = 0
        for dy in range(SS):
            i = ((y * SS + dy) * SW + x * SS) * 3
            for dx in range(SS):
                r += buf[i + dx * 3]; g += buf[i + dx * 3 + 1]; b += buf[i + dx * 3 + 2]
        o = (y * W + x) * 3
        out[o] = r // 4; out[o + 1] = g // 4; out[o + 2] = b // 4

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
