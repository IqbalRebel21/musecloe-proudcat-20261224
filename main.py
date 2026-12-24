#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene - wordless illustration.
A huge smug orange cat sits chest-out beside a tipped mug, one paw
planted in the coffee river it clearly made, coffee on its chin.
No text anywhere. Flat bold shapes, thick outlines, supersampled.
"""
import math, os
from PIL import Image, ImageDraw

S = 3                 # supersampling
W = H = 1024
INK = (43, 32, 38)
TEAL = (18, 105, 114)
TEAL_D = (13, 82, 92)
CREAM = (248, 220, 170)
CREAM_D = (232, 193, 138)
SUN = (255, 201, 84)
ORANGE = (244, 141, 52)
ORANGE_D = (214, 105, 32)
ORANGE_L = (255, 178, 94)
BELLY = (255, 238, 205)
PINK = (244, 130, 145)
COFFEE = (92, 48, 24)
COFFEE_L = (140, 82, 40)
COFFEE_XL = (196, 132, 76)
MUG = (226, 62, 74)
MUG_D = (184, 42, 58)
WHITE = (255, 251, 240)

img = Image.new("RGB", (W * S, H * S), TEAL)
d = ImageDraw.Draw(img, "RGBA")


def P(pts):
    return [(x * S, y * S) for x, y in pts]


def smooth(pts, closed=True, n=14):
    """Catmull-Rom spline through pts."""
    pts = list(pts)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(n):
            t = j / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(pts[-1])
    return out


def blob(pts, fill, outline=INK, ow=9):
    sp = smooth(pts)
    d.polygon(P(sp), fill=fill)
    if outline:
        d.line(P(sp), fill=outline, width=ow * S, joint="curve")


def ell(cx, cy, rx, ry, fill, outline=INK, ow=9):
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
              fill=fill, outline=outline, width=ow * S if outline else 1)


def line(pts, fill=INK, w=8, closed=False):
    sp = smooth(pts, closed=closed)
    d.line(P(sp), fill=fill, width=w * S, joint="curve")
    for x, y in (sp[0], sp[-1]):
        r = w / 2
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)


def arc(cx, cy, rx, ry, a0, a1, fill=INK, w=9):
    d.arc([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
          a0, a1, fill=fill, width=w * S)


# ---------------------------------------------------------------- room
d.rectangle([0, 0, W * S, 648 * S], fill=TEAL)
# subtle wall panels
for x in range(96, W, 160):
    d.line([(x * S, 0), (x * S, 648 * S)], fill=TEAL_D, width=5 * S)
d.rectangle([0, 648 * S, W * S, H * S], fill=CREAM)
d.line([(0, 648 * S), (W * S, 648 * S)], fill=INK, width=10 * S)
for y, x0 in ((736, -40), (836, 30), (936, -20)):
    d.line([(x0 * S, y * S), (W * S, (y - 26) * S)], fill=CREAM_D, width=7 * S)

# halo sun behind the cat's head - makes the silhouette pop
ell(408, 352, 318, 318, SUN, outline=INK, ow=10)
ell(408, 352, 272, 272, (255, 214, 120), outline=None)

# rug under cat
ell(430, 902, 360, 92, (196, 74, 84), ow=9)
ell(430, 902, 292, 66, (214, 96, 102), outline=None)

# ------------------------------------------------------- coffee river
# big winding spill: from mug (right) snaking to foreground puddle
river = [(742, 706), (700, 770), (612, 792), (560, 848), (612, 906),
         (560, 968), (660, 1006), (880, 1010), (1010, 986), (1004, 912),
         (900, 872), (806, 884), (742, 836), (806, 786), (812, 724),
         (782, 690)]
blob(river, COFFEE, ow=9)
# glossy highlights inside the spill
line([(796, 756), (742, 812), (800, 858), (902, 902), (962, 938)],
     COFFEE_L, w=17)
line([(660, 946), (780, 962), (900, 956)], COFFEE_L, w=15)
line([(640, 826), (600, 884), (648, 936)], COFFEE_XL, w=9)
for cx, cy, rx, ry in ((852, 812, 26, 13), (706, 908, 30, 14),
                        (922, 934, 22, 11), (628, 770, 18, 9)):
    ell(cx, cy, rx, ry, COFFEE_XL, outline=None)
# splash droplets flying off the river
for cx, cy, r in ((688, 700, 15), (646, 736, 11), (726, 648, 12),
                  (596, 812, 10), (858, 700, 13), (902, 762, 10),
                  (540, 922, 12), (486, 962, 9)):
    ell(cx, cy, r, r * 1.25, COFFEE, ow=6)
# brown paw prints trailing away from the spill toward viewer-left
def pawprint(cx, cy, s, ang=0):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(x, y):
        return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    blob([rot(-16, 8), rot(-14, -10), rot(0, -18), rot(14, -10), rot(16, 8),
          rot(6, 18), rot(-6, 18)], COFFEE, outline=None)
    for tx, ty in ((-22, -16), (-8, -26), (8, -26), (22, -16)):
        px, py = rot(tx, ty)
        ell(px, py, 7 * s, 9 * s, COFFEE, outline=None)

pawprint(508, 958, 1.15, -0.5)
pawprint(398, 992, 1.3, -0.35)
pawprint(596, 884, 0.9, -0.7)

# ------------------------------------------------------------ the mug
ell(812, 782, 118, 24, (0, 0, 0, 46), outline=None)  # ground shadow
# tipped on its side, mouth facing left/down toward the river
# handle first (behind body)
arc(888, 668, 62, 74, -95, 130, MUG_D, w=30)
arc(888, 668, 62, 74, -95, 130, INK, w=4)
# mug body: tilted trapezoid
blob([(726, 618), (848, 586), (884, 716), (762, 764), (716, 700)], MUG, ow=10)
# rim ellipse at the mouth
ell(738, 692, 34, 74, MUG_D, ow=9)
ell(738, 692, 20, 56, COFFEE, outline=None)
ell(732, 664, 9, 26, COFFEE_L, outline=None)
# white stripe + shine on mug
line([(776, 618), (806, 742)], WHITE, w=20)
line([(824, 606), (850, 706)], (255, 150, 150), w=10)
# coffee still pouring out of the mouth
blob([(724, 730), (752, 724), (748, 792), (716, 800), (708, 762)], COFFEE, outline=None)

# ---------------------------------------------------------------- cat
# tail curling around the front, striped, tip up proudly at left
tail = [(238, 872), (150, 884), (104, 828), (122, 756), (176, 724),
        (214, 762), (196, 824), (262, 838), (330, 852), (330, 896),
        (282, 904)]
blob(tail, ORANGE, ow=10)
for pts in ([(150, 776), (196, 800)], [(140, 832), (196, 850)],
            [(210, 866), (262, 880)]):
    line(pts, ORANGE_D, w=17)

# haunches + pear body, chest out
blob([(408, 452), (548, 486), (632, 600), (646, 764), (584, 884),
      (452, 922), (300, 912), (196, 842), (186, 688), (246, 540),
      (324, 468)], ORANGE, ow=11)
# side stripes
for pts in ([(228, 640), (292, 656)], [(222, 716), (288, 726)],
            [(600, 636), (540, 654)], [(612, 716), (548, 728)]):
    line(pts, ORANGE_D, w=18)
# cream chest / belly
blob([(408, 540), (492, 586), (516, 716), (478, 856), (398, 892),
      (316, 848), (300, 700), (332, 584)], BELLY, outline=None)

# hind foot splayed at base (right one hidden behind guilty paw/spill)
for cx, flip in ((252, -1),):
    ell(cx, 896, 86, 42, ORANGE_L, ow=10)
    for k in (-1, 0, 1):
        line([(cx + flip * 58, 878 + k * 16), (cx + flip * 82, 884 + k * 16)],
             INK, w=7)

# front legs: left planted clean, right reaching INTO the coffee
blob([(330, 690), (392, 690), (396, 862), (382, 902), (330, 902),
      (318, 856)], ORANGE, ow=10)
ell(356, 900, 46, 30, ORANGE_L, ow=9)
for k in (-1, 1):
    line([(356 + k * 18, 884), (356 + k * 18, 906)], INK, w=7)
# right leg stretched diagonally, paw submerged in the spill
blob([(468, 676), (528, 700), (596, 826), (622, 876), (566, 906),
      (512, 856), (452, 748)], ORANGE, ow=10)
ell(592, 888, 54, 36, ORANGE_L, ow=9)
# coffee coating the guilty paw + drip
blob([(548, 876), (592, 856), (640, 878), (636, 912), (584, 926),
      (546, 908)], COFFEE, outline=None)
ell(612, 928, 11, 17, COFFEE, outline=None)
for k in (-1, 1):
    line([(592 + k * 20, 884), (592 + k * 20, 906)], INK, w=7)
# ripple rings around the paw in the puddle (thin, inside the spill)
arc(604, 902, 72, 24, 15, 150, COFFEE_XL, w=6)

# ears - tall, alert, utterly innocent
blob([(252, 300), (216, 108), (240, 78), (386, 176), (372, 286)], ORANGE, ow=11)
blob([(564, 300), (600, 108), (576, 78), (430, 176), (444, 286)], ORANGE, ow=11)
blob([(262, 264), (244, 140), (348, 196), (342, 268)], PINK, outline=None)
blob([(554, 264), (572, 140), (468, 196), (474, 268)], PINK, outline=None)

# huge head, chin high
blob([(408, 150), (560, 188), (636, 320), (612, 470), (500, 556),
      (408, 572), (316, 556), (204, 470), (180, 320), (256, 188)],
     ORANGE, ow=11)
# forehead stripes
for x, tilt in ((330, -14), (408, 0), (486, 14)):
    line([(x + tilt, 176), (x, 238)], ORANGE_D, w=19)
# (no cheek stripes/tufts - they read as scribbles through the whiskers)
# cream muzzle
blob([(408, 396), (500, 414), (522, 486), (462, 546), (408, 554),
      (354, 546), (294, 486), (316, 414)], BELLY, outline=None)

# coffee evidence on the face: stain blob on right cheek + chin drip
blob([(500, 440), (540, 428), (556, 460), (534, 492), (500, 488),
      (486, 464)], COFFEE, outline=None)
ell(546, 508, 9, 14, COFFEE, outline=None)
blob([(392, 532), (424, 532), (420, 556), (404, 564), (394, 550)],
     COFFEE, outline=None)
ell(408, 572, 7, 11, COFFEE, outline=None)

# smug half-closed eyes: heavy lids, tiny pupils peeking, raised brows
for cx in (308, 508):
    ell(cx, 356, 62, 48, WHITE, ow=9)                    # eye white
    ell(cx, 372, 30, 26, (58, 128, 84), outline=None)    # iris low
    ell(cx, 376, 13, 17, INK, outline=None)              # pupil
    ell(cx - 10, 364, 7, 7, WHITE, outline=None)         # glint
    # heavy upper lid covering top 55% - the smug part
    d.pieslice([(cx - 64) * S, (356 - 52) * S, (cx + 64) * S, (356 + 52) * S],
               180, 360, fill=ORANGE)
    d.rectangle([(cx - 64) * S, (356 - 4) * S, (cx + 64) * S, 366 * S],
                fill=ORANGE)
    line([(cx - 62, 362), (cx, 378), (cx + 62, 362)], INK, w=11)  # lid line
    line([(cx - 56, 292), (cx + 4, 276), (cx + 58, 290)], INK, w=10)  # brow

# nose + asymmetric smug smirk (one corner curled higher)
blob([(380, 448), (436, 448), (424, 480), (408, 490), (392, 480)], PINK, ow=8)
line([(408, 488), (408, 506)], INK, w=8)
# left mouth small curve, right side long smirk sweeping up
line([(408, 506), (372, 522), (338, 514)], INK, w=10)
line([(408, 506), (452, 524), (496, 508), (512, 482)], INK, w=10)
ell(514, 480, 8, 8, INK, outline=None)
# tiny fang peeking from the smirk
blob([(462, 520), (484, 516), (474, 544)], WHITE, ow=6)

# whiskers - long, proud; right ones coffee-dipped
for sgn, dy in ((-1, -24), (-1, 4), (-1, 32), (1, -24), (1, 4), (1, 32)):
    x0 = 408 + sgn * 96
    line([(x0, 470 + dy), (408 + sgn * 190, 456 + dy * 1.5),
          (408 + sgn * 248, 452 + dy * 1.9)], INK, w=7)
for cx, cy in ((648, 512), (656, 458)):
    ell(cx, cy, 9, 13, COFFEE, outline=None)

# blush of pure innocence (left only - right cheek carries the stain)
ell(262, 446, 34, 19, (250, 160, 140, 170), outline=None)

# a few sparkles of innocence around the head
def sparkle(cx, cy, r):
    blob([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], WHITE, ow=5)

sparkle(128, 196, 34)
sparkle(700, 240, 28)
sparkle(120, 470, 22)

out = img.resize((W, H), Image.LANCZOS)
os.makedirs("/output", exist_ok=True)
out.save("/output/entry.png", optimize=True)
print("saved", out.size, os.path.getsize("/output/entry.png"), "bytes")
