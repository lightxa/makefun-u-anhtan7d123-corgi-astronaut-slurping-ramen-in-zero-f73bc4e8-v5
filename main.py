#!/usr/bin/env python3
"""Houston, the Noodles Escaped.

An original picture drawn entirely in code with Pillow: a cheerful corgi
in a tiny astronaut suit floats in zero gravity beside a round cabin
window overlooking Earth, lifting a tall cascade of instant ramen with
chopsticks while an escaped noodle loop lassos a floating egg.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor, downscaled at the end for smooth edges
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


# palette
NAVY = (16, 28, 58)
WALL_TOP = (38, 74, 104)
WALL_BOT = (18, 40, 72)
TEAL = (32, 178, 170)
ORANGE = (238, 140, 52)
ORANGE_D = (199, 102, 30)
CREAM = (255, 243, 222)
WHITE = (250, 252, 255)
SUIT_SH = (203, 218, 232)
INK = (38, 34, 48)
PINK = (244, 130, 150)
RED = (214, 48, 49)
RED_D = (160, 28, 38)
NOODLE = (255, 205, 92)
NOODLE_D = (232, 164, 54)
BROTH = (255, 158, 58)
BROWN = (122, 72, 38)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def circle(d, cx, cy, r, **kw):
    ellipse(d, cx, cy, r, r, **kw)


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        circle(d, x, y, width / 2, fill=fill)


def wavy(x0, y0, x1, y1, amp, waves, n=60, phase=0.0):
    out = []
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length, dx / length
    for i in range(n + 1):
        t = i / n
        off = math.sin(phase + t * waves * 2 * math.pi) * amp * math.sin(t * math.pi)
        out.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    return out


def star(d, cx, cy, r, fill):
    p = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        p.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts(p), fill=fill)


def draw_window(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = 292, 318, 248
    # porthole shadow + metal rim
    circle(d, cx + 10, cy + 14, r + 26, fill=(8, 18, 38, 160))
    circle(d, cx, cy, r + 26, fill=(148, 168, 188))
    circle(d, cx, cy, r + 14, fill=(96, 118, 142))
    circle(d, cx, cy, r, fill=(8, 16, 44))
    # space + Earth, clipped to the glass
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    rng = random.Random(7)
    for _ in range(130):
        x = cx + rng.uniform(-r, r)
        y = cy + rng.uniform(-r, r)
        if math.hypot(x - cx, y - cy) < r - 6:
            rr = rng.uniform(1.2, 3.4)
            circle(ld, x, y, rr, fill=(255, 255, 255, rng.randint(120, 255)))
    star(ld, cx - 150, cy - 150, 13, (255, 240, 180, 255))
    star(ld, cx + 168, cy - 96, 9, (200, 230, 255, 255))
    # Earth: big blue limb rising from the bottom of the window
    ex, ey, er = cx - 30, cy + 330, 330
    circle(ld, ex, ey, er, fill=(42, 128, 220))
    circle(ld, ex, ey, er, outline=(120, 210, 255), width=sc(7))
    # continents
    for (gx, gy, grx, gry) in [(cx - 150, cy + 120, 92, 52), (cx + 30, cy + 168, 118, 58),
                                (cx + 150, cy + 96, 62, 40), (cx - 40, cy + 226, 88, 42)]:
        ellipse(ld, gx, gy, grx, gry, fill=(74, 190, 110))
        ellipse(ld, gx - grx * 0.3, gy - gry * 0.3, grx * 0.55, gry * 0.6,
                fill=(110, 214, 128))
    # cloud swirls
    for (gx, gy, grx) in [(cx - 120, cy + 78, 96), (cx + 90, cy + 132, 120),
                           (cx - 10, cy + 196, 104), (cx + 170, cy + 176, 66)]:
        for k in range(4):
            ellipse(ld, gx - grx + k * grx * 0.62, gy + (k % 2) * 10 - 5,
                    grx * 0.42, 17, fill=(255, 255, 255, 225))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    circle(md, cx, cy, r, fill=255)
    img.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", img.size, 0), mask))
    d = ImageDraw.Draw(img, "RGBA")
    # glass sheen
    d.arc(box(cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26),
          start=118, end=196, fill=(210, 240, 255, 190), width=sc(13))
    d.arc(box(cx - r + 52, cy - r + 52, cx + r - 52, cy + r - 52),
          start=128, end=172, fill=(210, 240, 255, 110), width=sc(7))
    circle(d, cx, cy, r, outline=(60, 80, 104), width=sc(5))
    # rivets
    for i in range(12):
        a = i * math.pi / 6 + 0.13
        bx, by = cx + (r + 20) * math.cos(a), cy + (r + 20) * math.sin(a)
        circle(d, bx, by, 8, fill=(210, 224, 238))
        circle(d, bx - 2, by - 2, 3, fill=(255, 255, 255))


def egg(d, cx, cy, r, rot=0.0):
    # halved egg: white oval, orange yolk
    ellipse(d, cx, cy, r, r * 0.8, fill=WHITE, outline=(222, 206, 188), width=sc(3))
    circle(d, cx, cy, r * 0.46, fill=(255, 154, 36))
    circle(d, cx - r * 0.15, cy - r * 0.16, r * 0.16, fill=(255, 196, 96))


def naruto(d, cx, cy, r):
    circle(d, cx, cy, r, fill=WHITE, outline=(226, 205, 200), width=sc(3))
    spiral = []
    for i in range(46):
        t = i / 45
        a = t * 4.6 * math.pi
        rad = r * 0.78 * t
        spiral.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    line(d, spiral, (244, 110, 150), max(4, r * 0.2))


def draw_corgi(img):
    d = ImageDraw.Draw(img, "RGBA")
    # ---- backpack / life support behind body
    d.rounded_rectangle(box(806, 512, 928, 756), radius=sc(38),
                        fill=(176, 196, 216), outline=(110, 132, 158), width=sc(5))
    d.rounded_rectangle(box(830, 542, 904, 640), radius=sc(20), fill=TEAL)
    circle(d, 867, 682, 17, fill=RED)
    circle(d, 867, 722, 11, fill=(255, 205, 92))
    # air hose from pack to helmet
    line(d, wavy(828, 540, 800, 430, 16, 1.2), (120, 144, 170), 17)
    line(d, wavy(828, 540, 800, 430, 16, 1.2), (176, 198, 220), 9)

    # ---- legs kicking in zero gravity (behind body bottom)
    # left leg bent out
    line(d, [(618, 806), (540, 866), (472, 846)], WHITE, 62)
    line(d, [(618, 806), (540, 866), (472, 846)], SUIT_SH, 62)  # shade base re-drawn below
    line(d, [(618, 800), (544, 858), (478, 840)], WHITE, 56)
    ellipse(d, 452, 838, 44, 30, fill=ORANGE, outline=ORANGE_D, width=sc(4))  # boot
    ellipse(d, 438, 830, 20, 13, fill=(255, 178, 92))
    # right leg kicked up
    line(d, [(742, 812), (826, 852), (884, 796)], WHITE, 62)
    line(d, [(742, 806), (822, 844), (878, 792)], WHITE, 56)
    ellipse(d, 896, 778, 42, 30, fill=TEAL, outline=(20, 140, 134), width=sc(4))
    ellipse(d, 884, 768, 18, 12, fill=(120, 226, 218))

    # ---- fluffy tail peeking right of body
    circle(d, 838, 742, 40, fill=CREAM, outline=(232, 210, 182), width=sc(4))
    circle(d, 852, 722, 26, fill=WHITE)

    # ---- body suit: plump rounded torso
    ellipse(d, 684, 692, 158, 152, fill=WHITE)
    ellipse(d, 684, 692, 158, 152, outline=SUIT_SH, width=sc(5))
    ellipse(d, 626, 640, 92, 104, fill=(255, 255, 255, 120))
    # belly shading + orange belt stripe
    d.arc(box(684 - 150, 692 - 144, 684 + 150, 692 + 144), start=18, end=140,
          fill=SUIT_SH, width=sc(10))
    d.rounded_rectangle(box(586, 764, 800, 796), radius=sc(16), fill=ORANGE)
    d.rounded_rectangle(box(586, 764, 800, 780), radius=sc(8), fill=(255, 170, 84))
    circle(d, 684, 780, 17, fill=(255, 224, 130), outline=ORANGE_D, width=sc(4))
    # chest control panel
    d.rounded_rectangle(box(622, 636, 746, 726), radius=sc(18),
                        fill=(44, 70, 104), outline=(24, 44, 72), width=sc(4))
    d.rounded_rectangle(box(638, 650, 730, 682), radius=sc(8), fill=(140, 240, 220))
    line(d, [(646, 668), (668, 658), (686, 672), (706, 656), (724, 666)], (16, 110, 100), 5)
    for i, col in enumerate([RED, (255, 205, 92), TEAL]):
        circle(d, 652 + i * 32, 704, 11, fill=col)
        circle(d, 648 + i * 32, 700, 4, fill=(255, 255, 255, 200))
    # paw print mission patch
    circle(d, 578, 640, 34, fill=(255, 238, 205), outline=ORANGE, width=sc(5))
    ellipse(d, 578, 650, 15, 12, fill=ORANGE_D)
    for dx, dy in [(-18, -8), (-6, -16), (7, -16), (18, -8)]:
        ellipse(d, 578 + dx, 640 + dy, 7, 9, fill=ORANGE_D)

    # ---- left arm waving / reaching toward escaped egg
    line(d, [(566, 648), (478, 596), (428, 512)], WHITE, 58)
    line(d, [(566, 642), (482, 592), (434, 514)], (255, 255, 255), 48)
    d.arc(box(428 - 34, 512 - 34, 428 + 34, 512 + 34), start=200, end=340,
          fill=TEAL, width=sc(13))  # cuff
    circle(d, 420, 496, 34, fill=ORANGE, outline=ORANGE_D, width=sc(4))  # paw
    for dx, dy in [(-20, -22), (0, -30), (20, -22)]:
        circle(d, 420 + dx, 496 + dy, 13, fill=ORANGE, outline=ORANGE_D, width=sc(3))
    ellipse(d, 420, 504, 15, 11, fill=PINK)

    # ---- head inside helmet
    hx, hy = 684, 398
    # ears (tall corgi points) behind face
    for sgn in (-1, 1):
        base_x = hx + sgn * 92
        tip = (hx + sgn * 116, hy - 166)
        d.polygon(pts([(base_x - sgn * 58, hy - 78), tip, (base_x + sgn * 62, hy - 62)]),
                  fill=ORANGE, outline=ORANGE_D, width=sc(5))
        d.polygon(pts([(base_x - sgn * 26, hy - 84), (hx + sgn * 104, hy - 140),
                       (base_x + sgn * 34, hy - 70)]), fill=PINK)
    # face
    ellipse(d, hx, hy, 150, 134, fill=ORANGE)
    ellipse(d, hx, hy + 58, 104, 82, fill=CREAM)          # muzzle / cheeks
    ellipse(d, hx, hy - 62, 44, 78, fill=CREAM)           # white blaze
    ellipse(d, hx - 118, hy + 34, 40, 58, fill=ORANGE)    # cheek fluff sides
    ellipse(d, hx + 118, hy + 34, 40, 58, fill=ORANGE)
    ellipse(d, hx, hy + 52, 88, 70, fill=CREAM)
    # blush
    ellipse(d, hx - 104, hy + 52, 26, 15, fill=(255, 150, 140, 170))
    ellipse(d, hx + 104, hy + 52, 26, 15, fill=(255, 150, 140, 170))
    # eyes: big, shiny, glancing down-left at the noodles
    for sgn in (-1, 1):
        ex = hx + sgn * 62
        ellipse(d, ex, hy - 18, 21, 27, fill=INK)
        circle(d, ex - 6, hy - 30, 8, fill=WHITE)
        circle(d, ex + 7, hy - 6, 4, fill=(190, 220, 255))
        # happy brow arc
        d.arc(box(ex - 30, hy - 66, ex + 30, hy - 30), start=200, end=335,
              fill=ORANGE_D, width=sc(8))
    # nose
    ellipse(d, hx, hy + 34, 30, 21, fill=INK)
    ellipse(d, hx - 10, hy + 27, 11, 7, fill=(120, 118, 140))
    # open slurping mouth + tongue
    d.pieslice(box(hx - 46, hy + 52, hx + 46, hy + 138), start=8, end=172, fill=(122, 42, 48))
    ellipse(d, hx + 6, hy + 112, 30, 17, fill=PINK)
    line(d, [(hx + 6, hy + 100), (hx + 6, hy + 122)], (222, 96, 122), 5)
    d.arc(box(hx - 46, hy + 52, hx + 46, hy + 138), start=8, end=172,
          fill=ORANGE_D, width=sc(6))

    # ---- helmet bubble over head
    d.arc(box(hx - 208, hy - 230, hx + 208, hy + 186), start=148, end=32,
          fill=(232, 242, 252), width=sc(13))
    d.arc(box(hx - 196, hy - 218, hx + 196, hy + 174), start=148, end=32,
          fill=(150, 190, 224), width=sc(4))
    d.arc(box(hx - 176, hy - 198, hx + 176, hy + 154), start=128, end=205,
          fill=(255, 255, 255, 220), width=sc(15))
    d.arc(box(hx - 150, hy - 172, hx + 150, hy + 128), start=140, end=182,
          fill=(255, 255, 255, 130), width=sc(8))
    # helmet base ring where it meets the suit
    d.rounded_rectangle(box(hx - 118, hy + 158, hx + 118, hy + 196), radius=sc(19),
                        fill=(176, 196, 216), outline=(110, 132, 158), width=sc(4))
    circle(d, hx - 78, hy + 177, 9, fill=TEAL)
    circle(d, hx + 78, hy + 177, 9, fill=RED)
    # little antenna with star
    line(d, [(hx + 168, hy - 150), (hx + 216, hy - 216)], (176, 196, 216), 9)
    star(d, hx + 224, hy - 228, 20, (255, 214, 92))


def draw_bowl_and_noodles(img):
    d = ImageDraw.Draw(img, "RGBA")
    bx, by = 452, 836  # bowl centre
    # noodle cascade first (behind chopstick tips, in front of body):
    # strands hang from the lifted clump down into the bowl
    tip_x, tip_y = 566, 592
    for i in range(9):
        off = (i - 4) * 13
        sx = tip_x + off * 0.55
        ex = bx + off * 1.9
        col = NOODLE if i % 2 == 0 else NOODLE_D
        line(d, wavy(sx, tip_y + 6, ex, by - 18, 9, 2.1, phase=i * 1.1), col, 9)
    # one heroic strand looping from the clump up to the mouth
    line(d, wavy(tip_x - 8, tip_y - 4, 672, 498, 20, 2.0, phase=0.6), NOODLE, 10)
    line(d, wavy(tip_x + 14, tip_y - 2, 702, 502, 16, 2.4, phase=2.2), NOODLE_D, 8)
    # lifted clump
    for i in range(5):
        ellipse(d, tip_x + (i - 2) * 17, tip_y + (i % 2) * 10 - 4, 24, 15,
                fill=NOODLE if i % 2 == 0 else NOODLE_D)
    ellipse(d, tip_x, tip_y - 12, 44, 20, fill=(255, 222, 140))

    # bowl body: big red ramen bowl in the foreground
    d.pieslice(box(bx - 224, by - 150, bx + 224, by + 150), start=0, end=180, fill=RED)
    d.pieslice(box(bx - 224, by - 150, bx + 224, by + 150), start=0, end=180,
               outline=RED_D, width=sc(5))
    # decorative white wave band + dots
    for i in range(7):
        wx = bx - 168 + i * 56
        d.arc(box(wx - 26, by + 26, wx + 26, by + 78), start=180, end=360,
              fill=(255, 255, 255, 220), width=sc(7))
    for i in range(5):
        circle(d, bx - 112 + i * 56, by + 104, 7, fill=(255, 214, 120))
    # foot
    d.rounded_rectangle(box(bx - 74, by + 138, bx + 74, by + 162), radius=sc(10), fill=RED_D)
    # rim + broth surface
    ellipse(d, bx, by, 224, 58, fill=(255, 246, 230))
    ellipse(d, bx, by, 224, 58, outline=RED_D, width=sc(5))
    ellipse(d, bx, by, 202, 47, fill=BROTH)
    ellipse(d, bx - 40, by - 8, 130, 30, fill=(255, 186, 92))
    # noodle mound on the broth
    for i in range(6):
        mx = bx - 130 + i * 50
        d.arc(box(mx - 34, by - 44, mx + 34, by + 8), start=180, end=360,
              fill=NOODLE, width=sc(11))
        d.arc(box(mx - 20, by - 34, mx + 20, by - 2), start=180, end=360,
              fill=NOODLE_D, width=sc(8))
    # toppings in bowl
    egg(d, bx - 138, by - 22, 42)
    naruto(d, bx + 142, by - 20, 34)
    for (gx, gy) in [(bx - 40, by - 30), (bx + 30, by - 14), (bx + 78, by - 34), (bx - 84, by - 8)]:
        circle(d, gx, gy, 11, fill=(86, 196, 92), outline=(46, 150, 62), width=sc(4))
        circle(d, gx, gy, 4, fill=(190, 240, 180))
    # steam curls (they drift sideways in zero gravity)
    for i, sx in enumerate([bx - 150, bx + 150]):
        line(d, wavy(sx, by - 66, sx - 34, by - 150, 13, 1.6, phase=i * 1.7),
             (214, 232, 246), 7)


def draw_chopsticks_and_paw(img):
    d = ImageDraw.Draw(img, "RGBA")
    # right arm reaching across to hold the chopsticks
    line(d, [(796, 640), (806, 560), (772, 492)], WHITE, 58)
    line(d, [(792, 634), (800, 560), (768, 498)], WHITE, 48)
    d.arc(box(772 - 34, 492 - 34, 772 + 34, 492 + 34), start=300, end=120,
          fill=ORANGE, width=sc(13))  # cuff
    # chopsticks: long, from paw down-left to the noodle clump
    line(d, [(788, 462), (578, 584)], BROWN, 13)
    line(d, [(812, 492), (592, 606)], (150, 92, 48), 13)
    line(d, [(788, 462), (700, 516)], (196, 140, 88), 5)
    # paw gripping over the sticks
    circle(d, 782, 484, 38, fill=ORANGE, outline=ORANGE_D, width=sc(4))
    for dx, dy in [(-26, -18), (-8, -30), (14, -28), (30, -12)]:
        circle(d, 782 + dx, 484 + dy, 14, fill=ORANGE, outline=ORANGE_D, width=sc(3))
    ellipse(d, 782, 496, 17, 12, fill=PINK)


def draw_floating(img):
    d = ImageDraw.Draw(img, "RGBA")
    # escaped noodle loop lassoing a runaway egg, top centre
    ex, ey = 392, 128
    loop = []
    for i in range(73):
        a = i / 72 * 2 * math.pi
        loop.append((ex + 104 * math.cos(a), ey + 52 * math.sin(a) + 10 * math.sin(2 * a)))
    line(d, loop, NOODLE, 11)
    line(d, loop[::6], NOODLE_D, 4)
    # tail of the loop trailing back toward the bowl
    line(d, wavy(ex - 96, ey + 26, 300, 300, 18, 2.2, phase=1.0), NOODLE, 9)
    egg(d, ex, ey, 46)
    # motion ticks around the egg
    for (x0, y0, x1, y1) in [(ex + 128, ey - 34, ex + 162, ey - 48),
                             (ex + 136, ey + 6, ex + 174, ey + 2),
                             (ex + 124, ey + 42, ex + 156, ey + 58)]:
        line(d, [(x0, y0), (x1, y1)], (255, 240, 190), 7)
    # drifting toppings + broth droplets
    naruto(d, 142, 640, 40)
    naruto(d, 922, 300, 30)
    egg(d, 128, 790, 34)
    for (gx, gy, r) in [(196, 512, 13), (884, 142, 12), (946, 470, 11), (96, 392, 11)]:
        circle(d, gx, gy, r, fill=(86, 196, 92), outline=(46, 150, 62), width=sc(4))
        circle(d, gx, gy, r * 0.4, fill=(190, 240, 180))
    rng = random.Random(11)
    for _ in range(16):
        x, y = rng.uniform(60, 970), rng.uniform(60, 700)
        if math.hypot(x - 684, y - 376) < 230 or math.hypot(x - 292, y - 318) < 280:
            continue
        r = rng.uniform(5, 11)
        circle(d, x, y, r, fill=(255, 176, 84, 220))
        circle(d, x - r * 0.3, y - r * 0.3, r * 0.35, fill=(255, 232, 190, 230))
    # floating chili + spoon
    d.arc(box(858, 588, 946, 664), start=300, end=130, fill=RED, width=sc(17))
    line(d, [(930, 606), (946, 584)], (86, 196, 92), 9)
    # polish: broth droplets escaping the bowl + tiny star sparkles
    for (gx, gy, r) in [(318, 742, 9), (372, 700, 6), (646, 728, 8),
                        (700, 686, 5), (500, 690, 6)]:
        circle(d, gx, gy, r, fill=(255, 176, 84, 235))
        circle(d, gx - r * 0.3, gy - r * 0.3, r * 0.35, fill=(255, 238, 200, 240))
    for (gx, gy, r) in [(940, 392, 11), (906, 526, 8), (248, 560, 9)]:
        star(d, gx, gy, r, (255, 238, 180, 235))


def main():
    img = Image.new("RGBA", (W * S, H * S), NAVY + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    # cabin wall gradient
    for y in range(H):
        t = y / H
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=col + (255,), width=sc(1) + 1)
    # wall panels + rivets
    for (x0, y0, x1, y1) in [(36, 36, 988, 988), (596, 52, 972, 300), (52, 612, 300, 972)]:
        d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(30),
                            outline=(120, 160, 196, 90), width=sc(4))
    rng = random.Random(3)
    for _ in range(46):  # faint stars / dust on the wall
        x, y = rng.uniform(30, 994), rng.uniform(30, 994)
        circle(d, x, y, rng.uniform(1.4, 3), fill=(200, 226, 255, rng.randint(50, 130)))
    # warm glow behind the corgi
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    circle(gd, 660, 540, 400, fill=(255, 196, 110, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(90))))

    draw_window(img)
    draw_corgi(img)
    draw_bowl_and_noodles(img)
    draw_chopsticks_and_paw(img)
    draw_floating(img)

    # soft vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, H + 260), outline=(4, 8, 24, 150), width=sc(180))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(sc(70))))

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    targets = [os.path.join(here, "output", "entry.png")]
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        targets.append("/output/entry.png")
    for path in targets:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        out.save(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
