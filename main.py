#!/usr/bin/env python3
# Draft notes -- World's Worst Guard Dog: The Snack Heist
# 1. The joke must read in one glance: guard dog helps, raccoon steals.
# 2. So the dog gets a blue guard cap and a gold star badge on its collar.
# 3. The badge says "guard" without any lettering, which keeps it wordless.
# 4. The dog is huge and on the left; the raccoon is tiny and on the counter.
# 5. That size gap is the comedy: the big protector serves the small thief.
# 6. The dog's eyes squeeze shut in a proud, dopey grin, tongue lolling out.
# 7. One front paw stretches right and holds the loot sack wide open.
# 8. The other paw gives an enthusiastic thumbs-up to the whole crime.
# 9. Wag arcs around the tail sell how thrilled he is to be an accomplice.
# 10. The raccoon sits on the counter itself, right beside a tipped cookie jar.
# 11. Its cheeks bulge on both sides and one eye winks at the viewer.
# 12. One raccoon paw stuffs a cookie in; the other reaches for the sack.
# 13. Cookies spill from the jar and poke out of the sack so the loot is clear.
# 14. A night window with a moon sets the heist mood behind the dog.
# 15. The kitchen stays simple: tiles, one counter, cabinets, a shelf of jars.
# 16. Warm cream and teal keep the golden dog and grey raccoon popping out.
# 17. Thick dark outlines on every character keep silhouettes readable small.
# 18. Crumbs and a paw-print trail hint this is not their first raid tonight.
# 19. No captions, signs, labels or letters anywhere -- faces do the work.
# 20. Everything is drawn with plain shapes and encoded as PNG by hand.
import math
import os
import struct
import zlib

W, H = 1024, 768
px = bytearray(W * H * 3)

INK = (74, 44, 32)
CREAM = (255, 243, 214)
WALL = (250, 226, 178)
TILE = (238, 205, 155)
FLOOR = (196, 132, 92)
FLOOR_D = (170, 108, 72)
TEAL = (63, 143, 140)
TEAL_D = (44, 110, 108)
WOOD = (150, 94, 58)
WOOD_L = (186, 128, 82)
GOLD = (244, 178, 84)
GOLD_D = (214, 138, 55)
BROWN = (146, 90, 52)
PINK = (244, 130, 140)
RED = (205, 62, 58)
BLUE = (52, 92, 168)
BLUE_D = (38, 68, 130)
GREY = (128, 134, 146)
GREY_D = (84, 90, 104)
GREY_L = (196, 202, 212)
COOKIE = (206, 150, 88)
COOKIE_D = (120, 74, 40)
WHITE = (255, 252, 244)
BLACK = (38, 30, 28)
YELLOW = (250, 205, 70)
GREEN = (110, 180, 96)


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(col)


def rect(x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i + 3] = bytes(col)


def rellipse(cx, cy, rx, ry, ang, col):
    ca, sa = math.cos(ang), math.sin(ang)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext + 1)):
        for x in range(int(cx - ext), int(cx + ext + 1)):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                put(x, y, col)


def ellipse(cx, cy, rx, ry, col, outline=None, ow=6):
    if outline:
        rellipse(cx, cy, rx + ow, ry + ow, 0.0, outline)
    rellipse(cx, cy, rx, ry, 0.0, col)


def rellipse_o(cx, cy, rx, ry, ang, col, outline=INK, ow=6):
    if outline:
        rellipse(cx, cy, rx + ow, ry + ow, ang, outline)
    rellipse(cx, cy, rx, ry, ang, col)


def circle(cx, cy, r, col, outline=None, ow=5):
    ellipse(cx, cy, r, r, col, outline, ow)


def poly(points, col, outline=None, ow=6):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, col)
    if outline:
        n = len(points)
        for i in range(n):
            line(points[i], points[(i + 1) % n], ow, outline)


def line(p1, p2, width, col):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    r = width / 2.0
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= r:
                put(x, y, col)


def limb(p1, p2, width, col, outline=INK):
    line(p1, p2, width + 12, outline)
    line(p1, p2, width, col)


def arc(cx, cy, rx, ry, a0, a1, width, col):
    steps = max(12, int(abs(a1 - a0) * 40))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev, p, width, col)
        prev = p


def curve(points, width, col, outline=None):
    if outline:
        for i in range(len(points) - 1):
            line(points[i], points[i + 1], width + 12, outline)
    for i in range(len(points) - 1):
        line(points[i], points[i + 1], width, col)


def star(cx, cy, r, col, outline=INK):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    poly(pts, col, outline, 4)


def cookie(cx, cy, r):
    circle(cx, cy, r, COOKIE, COOKIE_D, 4)
    for dx, dy in ((-0.4, -0.3), (0.3, -0.45), (0.45, 0.3), (-0.25, 0.4), (0.05, 0.05)):
        circle(int(cx + dx * r), int(cy + dy * r), max(3, r // 6), COOKIE_D)


def heart(cx, cy, s, col):
    circle(cx - s // 2, cy - s // 3, s // 2, col)
    circle(cx + s // 2, cy - s // 3, s // 2, col)
    poly([(cx - s, cy - s // 4), (cx + s, cy - s // 4), (cx, cy + s)], col)


def sparkle(cx, cy, s, col=YELLOW):
    poly([(cx, cy - s), (cx + s // 4, cy - s // 4), (cx + s, cy),
          (cx + s // 4, cy + s // 4), (cx, cy + s), (cx - s // 4, cy + s // 4),
          (cx - s, cy), (cx - s // 4, cy - s // 4)], col)


def kitchen():
    rect(0, 0, W, 575, WALL)
    # backsplash tiles behind the counter
    for row in range(4):
        for col_i in range(9):
            x = 500 + col_i * 60 + (30 if row % 2 else 0)
            y = 205 + row * 58
            rect(x, y, x + 54, y + 52, TILE)
    rect(0, 575, W, H, FLOOR)
    for i in range(9):
        line((i * 140 - 80, H), (i * 115 + 60, 575), 5, FLOOR_D)
    line((0, 640), (W, 640), 5, FLOOR_D)
    line((0, 712), (W, 712), 5, FLOOR_D)
    # night window, top left
    rect(36, 34, 252, 238, INK)
    rect(48, 46, 240, 226, (44, 58, 104))
    circle(186, 96, 30, (250, 232, 170))
    circle(172, 88, 26, (44, 58, 104))
    for sx, sy in ((80, 80), (120, 140), (90, 190), (210, 180), (150, 70)):
        sparkle(sx, sy, 9, WHITE)
    rect(138, 46, 150, 226, INK)
    rect(48, 128, 240, 140, INK)
    poly([(36, 34), (86, 34), (70, 238), (36, 238)], RED, INK, 4)
    poly([(252, 34), (202, 34), (218, 238), (252, 238)], RED, INK, 4)
    # shelf with plain jars, top right
    rect(700, 128, 990, 144, WOOD)
    rect(700, 128, 990, 136, WOOD_L)
    for jx, jc, jh in ((740, TEAL, 62), (812, RED, 48), (880, YELLOW, 70), (948, GREEN, 52)):
        rect(jx - 24, 128 - jh, jx + 24, 128, jc)
        rect(jx - 27, 122 - jh, jx + 27, 132 - jh, INK)
        ellipse(jx, 112 - jh // 3, 13, 16, CREAM)
    # counter: wooden top, teal cabinets
    rect(492, 468, W, 712, TEAL)
    rect(492, 468, W, 712, TEAL)
    for dx in (520, 688, 856):
        rect(dx, 492, dx + 140, 688, TEAL_D)
        rect(dx + 10, 502, dx + 130, 678, TEAL)
        circle(dx + 118, 590, 9, YELLOW, INK, 3)
    rect(478, 432, W, 472, WOOD)
    rect(478, 432, W, 446, WOOD_L)
    line((478, 472), (W, 472), 6, INK)
    line((478, 432), (W, 432), 5, INK)


def snacks_on_counter():
    # cake stand behind the raccoon
    ellipse(600, 428, 58, 12, GREY_L, INK, 4)
    rect(592, 396, 608, 428, GREY_L)
    ellipse(600, 392, 56, 30, PINK, INK, 5)
    ellipse(600, 372, 44, 24, CREAM, INK, 4)
    circle(600, 348, 13, RED, INK, 3)
    line((600, 348), (612, 330), 5, GREEN)
    # tipped cookie jar spilling to the right
    rellipse_o(920, 398, 62, 44, -0.5, (170, 216, 222), INK, 6)
    rellipse_o(920, 398, 46, 30, -0.5, (210, 238, 242), None)
    cookie(902, 392, 24)
    cookie(938, 410, 20)
    ellipse(862, 356, 30, 14, RED, INK, 4)   # jar lid tossed aside
    circle(862, 348, 8, RED, INK, 3)
    cookie(972, 434, 20)
    cookie(1002, 420, 16)
    # chip bag
    poly([(958, 300), (1012, 292), (1020, 392), (950, 398)], RED, INK, 5)
    poly([(958, 300), (1012, 292), (1014, 322), (956, 330)], YELLOW)
    circle(985, 356, 20, YELLOW, INK, 3)
    # scattered crumbs
    for cx, cy in ((700, 452), (742, 462), (830, 455), (880, 464), (660, 464)):
        circle(cx, cy, 5, COOKIE_D)


def loot_sack():
    # cookies poking out of the open sack first
    cookie(662, 384, 26)
    cookie(706, 378, 28)
    cookie(684, 362, 22)
    poly([(622, 398), (736, 398), (724, 472), (634, 472)], (168, 124, 78), INK, 6)
    ellipse(679, 400, 58, 16, (196, 152, 100), INK, 5)
    ellipse(679, 400, 42, 10, (110, 76, 44))
    # sack patch and stitching, no lettering
    rect(656, 428, 702, 462, (196, 152, 100))
    for sx in range(660, 700, 12):
        line((sx, 428), (sx + 6, 428), 4, INK)
        line((sx, 462), (sx + 6, 462), 4, INK)


def raccoon():
    # striped tail curling right, behind the body
    curve([(838, 420), (892, 428), (922, 396), (918, 356)], 40, GREY, INK)
    for tx, ty in ((884, 426), (912, 402), (920, 372)):
        circle(tx, ty, 17, GREY_D)
    # body sitting on the counter
    ellipse(782, 382, 72, 66, GREY, INK, 6)
    ellipse(782, 398, 44, 46, GREY_L)
    ellipse(736, 446, 34, 15, GREY_D, INK, 4)   # feet
    ellipse(828, 446, 34, 15, GREY_D, INK, 4)
    # arm reaching left toward the sack
    limb((724, 372), (676, 402), 30, GREY)
    circle(668, 406, 18, GREY_D, INK, 4)
    # head with pointy ears
    poly([(724, 238), (736, 184), (772, 224)], GREY, INK, 5)
    poly([(840, 238), (828, 184), (792, 224)], GREY, INK, 5)
    poly([(736, 226), (742, 200), (760, 222)], PINK)
    poly([(828, 226), (822, 200), (804, 222)], PINK)
    circle(782, 282, 72, GREY, INK, 6)
    # bulging stuffed cheeks
    circle(722, 322, 30, GREY_L, INK, 4)
    circle(842, 322, 30, GREY_L, INK, 4)
    # bandit mask
    rellipse(782, 274, 66, 30, 0.0, BLACK)
    circle(752, 272, 15, WHITE)
    circle(812, 272, 15, WHITE)
    circle(756, 274, 7, BLACK)                 # eye glancing at the loot
    arc(812, 272, 11, 8, 0.15 * math.pi, 0.85 * math.pi, 6, BLACK)  # wink
    # muzzle and smug grin
    ellipse(782, 322, 36, 26, CREAM, INK, 4)
    ellipse(782, 308, 13, 9, BLACK)
    arc(782, 322, 26, 18, 0.1 * math.pi, 0.75 * math.pi, 6, INK)
    # paw stuffing a cookie into its mouth
    limb((826, 376), (806, 338), 30, GREY)
    cookie(800, 330, 24)
    circle(818, 352, 16, GREY_D, INK, 4)
    sparkle(700, 210, 16)
    sparkle(884, 238, 13)


def dog():
    # wagging tail with motion arcs
    curve([(176, 620), (96, 580), (66, 492), (84, 424)], 46, GOLD, INK)
    circle(86, 420, 26, CREAM, INK, 5)
    arc(120, 470, 78, 96, 2.5, 4.1, 9, GOLD_D)
    arc(120, 470, 112, 132, 2.6, 4.0, 9, GOLD_D)
    # body
    ellipse(318, 548, 162, 178, GOLD, INK, 7)
    ellipse(340, 580, 104, 128, CREAM)
    circle(232, 500, 34, GOLD_D)               # spot
    # feet
    ellipse(238, 716, 66, 30, GOLD, INK, 6)
    ellipse(420, 716, 66, 30, GOLD, INK, 6)
    for tx in (212, 240, 268, 394, 422, 450):
        line((tx, 700), (tx, 722), 5, INK)
    # left arm: big thumbs-up
    limb((196, 506), (128, 428), 54, GOLD)
    circle(122, 416, 36, GOLD, INK, 6)
    limb((128, 396), (124, 336), 34, GOLD)      # thumb
    circle(124, 330, 20, GOLD, INK, 5)
    for fx in (104, 126, 148):
        arc(fx, 424, 11, 14, 0.1 * math.pi, 0.9 * math.pi, 5, INK)
    # right arm stretched out, holding the loot sack open
    limb((428, 512), (612, 452), 56, GOLD)
    circle(626, 448, 34, GOLD, INK, 6)
    for fx, fy in ((606, 424), (632, 418), (654, 430)):
        circle(fx, fy, 13, GOLD, INK, 4)
    # floppy ears behind the head
    rellipse_o(196, 318, 52, 108, 0.35, BROWN, INK, 6)
    rellipse_o(452, 300, 44, 88, -0.4, BROWN, INK, 6)
    # head
    ellipse(322, 288, 158, 140, GOLD, INK, 7)
    circle(238, 352, 34, (250, 196, 120))       # cheek blush patches
    circle(420, 352, 30, (250, 196, 120))
    # muzzle pushed toward the raccoon
    ellipse(414, 338, 92, 64, CREAM, INK, 6)
    ellipse(492, 314, 30, 23, BLACK)
    circle(482, 306, 8, WHITE)
    # huge open grin with teeth and lolling tongue
    poly([(372, 366), (478, 356), (452, 416), (396, 420)], (122, 44, 48), INK, 5)
    poly([(380, 366), (474, 357), (468, 382), (388, 388)], WHITE)
    rellipse_o(430, 428, 30, 44, 0.25, PINK, INK, 5)
    line((424, 402), (438, 452), 5, (214, 96, 110))
    # squeezed-shut happy eyes and raised brows
    arc(272, 272, 34, 26, 1.08 * math.pi, 1.92 * math.pi, 11, INK)
    arc(392, 262, 30, 23, 1.08 * math.pi, 1.92 * math.pi, 11, INK)
    arc(272, 226, 36, 20, 1.15 * math.pi, 1.85 * math.pi, 9, BROWN)
    arc(392, 218, 32, 18, 1.15 * math.pi, 1.85 * math.pi, 9, BROWN)
    # guard cap, tilted with pride
    poly([(196, 218), (224, 140), (330, 104), (438, 140), (452, 206),
          (330, 176)], BLUE, INK, 6)
    rellipse_o(486, 196, 74, 20, 0.18, BLUE_D, INK, 5)   # brim toward thief
    star(326, 150, 26, YELLOW)
    # red collar with gold guard badge
    arc(322, 404, 118, 74, 0.12 * math.pi, 0.88 * math.pi, 30, RED)
    arc(322, 404, 118, 74, 0.12 * math.pi, 0.88 * math.pi, 30, RED)
    star(356, 486, 30, YELLOW)


def extras():
    heart(540, 250, 26, PINK)
    heart(596, 196, 19, RED)
    sparkle(512, 330, 15)
    # crumb and paw-print trail across the floor
    for cx, cy in ((540, 700), (596, 724), (656, 700), (716, 726)):
        ellipse(cx, cy, 15, 11, FLOOR_D)
        for dx in (-14, 0, 14):
            circle(cx + dx, cy - 16, 6, FLOOR_D)
    for cx, cy in ((500, 660), (612, 668), (700, 656)):
        circle(cx, cy, 6, COOKIE_D)


def draw():
    kitchen()
    snacks_on_counter()
    raccoon()
    dog()
    # The loot sack sits in front of the counter edge so the helping
    # gesture cannot be missed: dog paw grips its rim, raccoon paw
    # reaches inside for the next cookie.
    loot_sack()
    circle(624, 446, 32, GOLD, INK, 6)
    for fx, fy in ((604, 422), (630, 416), (652, 428)):
        circle(fx, fy, 13, GOLD, INK, 4)
    limb((730, 368), (696, 392), 30, GREY)
    circle(694, 394, 18, GREY_D, INK, 4)
    extras()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
