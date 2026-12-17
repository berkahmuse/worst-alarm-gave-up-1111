#!/usr/bin/env python3
"""The world's worst alarm clock gave up and fell asleep on the cat.
Pure stdlib. No text anywhere. Deterministic 1024x1024 PNG."""
import math, os, struct, zlib

W = H = 1024
SS = 2
IW, IH = W * SS, H * SS
buf = bytearray(IW * IH * 3)

OUT = (38, 44, 74)          # dark outline
WALL = (214, 240, 238)
WALL2 = (196, 231, 230)
FLOOR = (238, 190, 138)
FLOOR2 = (226, 172, 118)
ORANGE = (247, 145, 48)
ORANGE_D = (222, 112, 30)
CREAM = (255, 243, 214)
PINK = (255, 158, 178)
PURPLE = (124, 92, 214)
PURPLE_D = (96, 66, 184)
YELLOW = (255, 201, 60)
MINT = (110, 214, 190)
TEAL = (38, 170, 190)
WHITE = (255, 255, 255)
RED = (238, 92, 92)


def px(x, y, c):
    if 0 <= x < IW and 0 <= y < IH:
        i = (y * IW + x) * 3
        buf[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                px(x, y, c)


def ring(cx, cy, rx, ry, wdt, c, rot=0.0):
    ellipse(cx, cy, rx, ry, c, rot)
    ellipse(cx, cy, rx - wdt, ry - wdt, WALL, rot)  # caller repaints inside if needed


def poly(pts, c):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                px(x, y, c)


def line(x1, y1, x2, y2, wdt, c):
    x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, wdt * SS / 2
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            if (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2 <= r * r:
                px(x, y, c)


def arc(cx, cy, rx, ry, a0, a1, wdt, c):
    steps = max(24, int(abs(a1 - a0) * 60))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], wdt, c)
        prev = p


def outlined_ellipse(cx, cy, rx, ry, fill, ow=9, rot=0.0):
    ellipse(cx, cy, rx + ow / 2, ry + ow / 2, OUT, rot)
    ellipse(cx, cy, rx - ow / 2, ry - ow / 2, fill, rot)


def outlined_poly(pts, fill, ow=9):
    poly(pts, fill)
    for i in range(len(pts)):
        line(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0],
             pts[(i + 1) % len(pts)][1], ow, OUT)


def rect(x, y, w, h, c):
    for yy in range(int(y * SS), int((y + h) * SS)):
        for xx in range(int(x * SS), int((x + w) * SS)):
            px(xx, yy, c)


def draw():
    # ---- room ----
    rect(0, 0, W, 800, WALL)
    rect(0, 560, W, 240, WALL2)
    rect(0, 800, W, 224, FLOOR)
    line(0, 800, W, 800, 8, OUT)
    for x in (150, 420, 700, 930):
        line(x, 812, x - 60, 1024, 5, FLOOR2)

    # ---- round window, sun already high (midday, still asleep) ----
    outlined_ellipse(150, 148, 108, 108, (255, 248, 220), 10)
    ellipse(150, 118, 40, 40, YELLOW)
    for a in range(0, 360, 45):
        r = math.radians(a)
        line(150 + 52 * math.cos(r), 118 + 52 * math.sin(r),
             150 + 68 * math.cos(r), 118 + 68 * math.sin(r), 8, YELLOW)
    line(150, 44, 150, 252, 9, OUT)
    line(46, 148, 254, 148, 9, OUT)
    ellipse(196, 206, 42, 20, WHITE)
    ellipse(104, 214, 34, 16, WHITE)

    # ---- dream bubble with a fish (from the cat's head, top right) ----
    ellipse(468, 300, 17, 17, WHITE); arc(468, 300, 17, 17, 0, 6.29, 6, OUT)
    ellipse(522, 248, 25, 25, WHITE); arc(522, 248, 25, 25, 0, 6.29, 6, OUT)
    outlined_ellipse(742, 150, 196, 112, WHITE, 9)
    # fish
    outlined_ellipse(724, 152, 92, 52, TEAL, 8)
    outlined_poly([(806, 152), (872, 102), (872, 202)], TEAL, 8)
    ellipse(692, 140, 10, 10, OUT)
    arc(664, 158, 18, 14, -0.4, 1.5, 7, OUT)          # fish smile
    arc(742, 128, 34, 30, -1.2, 0.6, 7, OUT)          # gill
    ellipse(640, 206, 13, 13, (190, 232, 250))
    ellipse(668, 222, 9, 9, (190, 232, 250))

    # ---- big soft rug / bed ----
    outlined_ellipse(520, 872, 452, 118, (255, 183, 197), 10)
    ellipse(520, 862, 392, 88, (255, 205, 216))
    # pillow under the head
    outlined_ellipse(196, 688, 178, 80, (168, 216, 255), 9, rot=-0.08)

    # ---- tail curling out right ----
    arc(892, 742, 96, 74, -2.6, 1.2, 52, OUT)
    arc(892, 742, 96, 74, -2.6, 1.2, 36, ORANGE)
    arc(948, 700, 30, 52, -1.2, 1.4, 36, ORANGE_D)

    # ---- giant cat body, belly-up ----
    outlined_ellipse(548, 648, 392, 238, ORANGE, 11)
    # belly
    outlined_ellipse(572, 678, 272, 176, CREAM, 8)
    # body stripes (top edge)
    for x, y in ((330, 478), (420, 452), (770, 470)):
        line(x, y, x + 6, y + 44, 15, ORANGE_D)

    # hind paws kicked up in the air
    for cx, cy, rot in ((792, 428, 0.35), (902, 512, 0.7)):
        line(cx - 40, cy + 90, cx, cy + 18, 74, OUT)
        line(cx - 40, cy + 90, cx, cy + 18, 56, ORANGE)
        outlined_ellipse(cx, cy, 58, 66, ORANGE, 9, rot=rot)
        ellipse(cx, cy + 12, 27, 23, PINK)
        for dx in (-32, 0, 32):
            ellipse(cx + dx, cy - 26, 11, 13, PINK)

    # ---- head, blissfully asleep on the pillow ----
    outlined_poly([(118, 468), (96, 356), (208, 412)], ORANGE, 10)   # ear L
    outlined_poly([(122, 448), (112, 384), (176, 420)], PINK, 5)
    outlined_poly([(330, 428), (398, 344), (420, 466)], ORANGE, 10)  # ear R
    outlined_poly([(352, 436), (392, 380), (402, 452)], PINK, 5)
    outlined_ellipse(262, 556, 172, 158, ORANGE, 11)
    ellipse(262, 616, 108, 76, CREAM)                                  # muzzle
    for x in (208, 262, 316):                                          # forehead stripes
        line(x, 420, x, 468, 15, ORANGE_D)
    arc(196, 548, 34, 26, 0.25, 2.9, 11, OUT)                          # closed eye L
    arc(330, 548, 34, 26, 0.25, 2.9, 11, OUT)                          # closed eye R
    outlined_ellipse(263, 596, 20, 14, PINK, 6)                        # nose
    arc(240, 612, 24, 18, 0.2, 2.6, 8, OUT)                            # smile L
    arc(288, 612, 24, 18, 0.5, 2.95, 8, OUT)                           # smile R
    ellipse(150, 606, 30, 19, PINK)                                    # cheeks
    ellipse(378, 606, 30, 19, PINK)
    for dy in (-14, 8):
        line(96, 596 + dy, 168, 606 + dy, 6, OUT)                      # whiskers
        line(360, 606 + dy, 432, 596 + dy, 6, OUT)

    # ================================================================
    # THE CLOCK: gave up, curled up asleep ON the cat's belly
    # ================================================================
    cx, cy = 566, 536
    # droopy bells, flopped down limp either side (big, clearly bells)
    line(cx - 78, cy - 96, cx - 118, cy - 78, 15, OUT)
    line(cx + 78, cy - 96, cx + 118, cy - 78, 15, OUT)
    outlined_ellipse(cx - 140, cy - 66, 64, 40, YELLOW, 10, rot=0.8)
    outlined_ellipse(cx + 140, cy - 66, 64, 40, YELLOW, 10, rot=-0.8)
    ellipse(cx - 152, cy - 52, 22, 13, (255, 226, 130))
    ellipse(cx + 152, cy - 52, 22, 13, (255, 226, 130))
    line(cx, cy - 118, cx, cy - 140, 12, OUT)
    outlined_ellipse(cx, cy - 150, 19, 19, RED, 7)                     # top knob
    # body + face
    outlined_ellipse(cx, cy, 128, 128, PURPLE, 11)
    outlined_ellipse(cx, cy, 100, 100, CREAM, 7)
    # hour dots only (no numerals)
    for a in range(0, 360, 30):
        r = math.radians(a)
        ellipse(cx + 78 * math.cos(r), cy + 78 * math.sin(r), 6, 6, PURPLE_D)
    # sleepy closed eyes (happy arcs), high on the face
    arc(cx - 40, cy - 34, 22, 17, 0.25, 2.9, 11, OUT)
    arc(cx + 40, cy - 34, 22, 17, 0.25, 2.9, 11, OUT)
    ellipse(cx - 66, cy + 8, 18, 12, PINK)
    ellipse(cx + 66, cy + 8, 18, 12, PINK)
    # clock hands drooping down-out, defeated (clear of the mouth)
    line(cx, cy + 2, cx - 34, cy + 34, 11, OUT)
    line(cx, cy + 2, cx + 38, cy + 28, 9, OUT)
    ellipse(cx, cy + 2, 10, 10, RED)
    # tiny snoring open mouth + big drool bubble
    outlined_ellipse(cx, cy + 52, 16, 20, (146, 64, 84), 6)
    ellipse(cx, cy + 62, 10, 8, PINK)
    outlined_ellipse(cx + 40, cy + 62, 17, 17, (196, 236, 252), 5)
    ellipse(cx + 34, cy + 56, 5, 5, WHITE)
    # tiny blanket tucked over its lower half, wavy top edge, wider than body
    poly([(cx - 122, cy + 88), (cx + 122, cy + 88), (cx + 104, cy + 152),
          (cx - 104, cy + 152)], MINT)
    for dx in (-82, -28, 28, 82):                                      # scalloped top edge
        arc(cx + dx, cy + 88, 28, 16, 3.14, 6.29, 9, OUT)
    line(cx - 122, cy + 88, cx - 104, cy + 152, 9, OUT)
    line(cx + 122, cy + 88, cx + 104, cy + 152, 9, OUT)
    arc(cx, cy + 152, 104, 22, 0, 3.14, 9, OUT)
    for dx in (-64, 0, 64):                                            # blanket dots
        ellipse(cx + dx, cy + 122, 10, 10, WHITE)
    # (feet drawn after the cat's arm, dangling over it)
    # one clock arm hugging the cat's belly (hand flat on the fur)
    arc(cx - 104, cy + 52, 56, 58, 2.2, 4.4, 32, OUT)
    arc(cx - 104, cy + 52, 56, 58, 2.2, 4.4, 19, PURPLE)
    outlined_ellipse(cx - 158, cy + 102, 26, 22, CREAM, 7, rot=0.4)   # hand gripping fur
    line(cx - 172, cy + 92, cx - 160, cy + 106, 6, OUT)
    line(cx - 158, cy + 88, cx - 148, cy + 104, 6, OUT)

    # ---- cat's front paw wrapped around the clock like a teddy ----
    arc(cx + 10, cy + 84, 156, 108, 0.1, 2.55, 68, OUT)
    arc(cx + 10, cy + 84, 156, 108, 0.1, 2.55, 50, ORANGE)
    outlined_ellipse(cx + 162, cy + 104, 47, 43, ORANGE, 9)           # paw ON the arm's end, hugging clock
    for dx in (-19, 1, 21):
        line(cx + 162 + dx, cy + 76, cx + 162 + dx, cy + 98, 7, OUT)  # toe lines
    ellipse(cx + 162, cy + 118, 18, 13, PINK)
    # clock's little feet dangling out of the blanket, resting on the cat's arm
    line(cx - 44, cy + 140, cx - 54, cy + 196, 28, OUT)
    line(cx - 44, cy + 140, cx - 54, cy + 196, 17, PURPLE_D)
    outlined_ellipse(cx - 62, cy + 208, 34, 19, OUT, 4)
    line(cx + 44, cy + 140, cx + 54, cy + 196, 28, OUT)
    line(cx + 44, cy + 140, cx + 54, cy + 196, 17, PURPLE_D)
    outlined_ellipse(cx + 62, cy + 208, 34, 19, OUT, 4)

    # ---- sparse evidence of failed attempts, tidily abandoned ----
    # bent trumpet, left floor (clear of the rug)
    poly([(36, 946), (132, 922), (136, 954), (42, 978)], YELLOW)
    line(36, 946, 132, 922, 8, OUT); line(42, 978, 136, 954, 8, OUT)
    outlined_ellipse(144, 938, 20, 34, YELLOW, 8)
    line(70, 936, 64, 906, 10, OUT)
    ellipse(64, 900, 11, 11, YELLOW); arc(64, 900, 11, 11, 0, 6.29, 5, OUT)
    # feather tickler dropped mid-floor
    line(402, 972, 492, 940, 9, OUT)
    outlined_ellipse(512, 922, 48, 24, (190, 160, 255), 7, rot=-0.4)
    outlined_ellipse(528, 908, 38, 19, (206, 184, 255), 6, rot=-0.55)
    line(472, 944, 560, 906, 6, OUT)
    line(500, 928, 516, 904, 5, OUT)
    line(524, 920, 544, 898, 5, OUT)
    # tipped empty bucket, right floor
    outlined_poly([(852, 918), (948, 896), (962, 962), (868, 982)], TEAL, 9)
    outlined_ellipse(856, 950, 18, 34, (190, 232, 250), 8)
    arc(908, 892, 44, 26, 3.3, 6.1, 8, OUT)


def save(path):
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * IW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            j = (y * W + x) * 3
            n = SS * SS
            out[j], out[j + 1], out[j + 2] = r // n, g // n, b // n
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    draw()
    target = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"
    print(target, save(target))
