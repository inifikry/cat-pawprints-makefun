#!/usr/bin/env python3
"""The Cat Is Innocent: a very good cat, a birthday cake, and a frosting trail.

Pure stdlib. Draws flat shapes into a 2x supersampled buffer, box-downsamples
for antialiasing, and writes a 1024x1024 PNG to /output/entry.png with a
hand-rolled PNG encoder (zlib + struct, no Pillow).
"""
import math
import os
import struct
import zlib

SS = 2
W = H = 1024
SW, SH = W * SS, H * SS

# Palette: warm wall, teal floor, orange cat, pink cake. High contrast so the
# gag (pink pawprints from cake to cat) reads at thumbnail size.
WALL = (255, 240, 209)
WALL_DOT = (250, 222, 178)
FLOOR = (43, 138, 133)
FLOOR_LINE = (34, 116, 112)
RUG = (255, 250, 235)
RUG_EDGE = (244, 164, 164)
INK = (74, 44, 34)
ORANGE = (245, 141, 52)
ORANGE_DARK = (214, 102, 33)
CREAM = (255, 243, 222)
PINK = (244, 114, 164)
PINK_DARK = (219, 72, 130)
PINK_LIGHT = (255, 183, 213)
FROST = (255, 251, 246)
RED = (214, 40, 57)
GOLD = (250, 190, 60)
TEAL = (23, 107, 115)
WHITE = (255, 255, 255)
SHADOW = (31, 105, 101)


class Canvas:
    def __init__(self):
        self.px = bytearray(SW * SH * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= SH:
            return
        x0 = max(0, x0)
        x1 = min(SW - 1, x1)
        if x1 < x0:
            return
        i = (y * SW + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self._span(y, int(x0 * SS), int(x1 * SS) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(y, int(cx - dx), int(cx + dx), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[i]), int(xs[i + 1]), color)

    def line(self, x0, y0, x1, y1, width, color):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0, y0, width / 2, color)
        self.circle(x1, y1, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 4))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                        (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)


def pawprint(c, cx, cy, s, color, flip=1):
    """One big frosting pawprint: main pad plus three toes."""
    c.ellipse(cx, cy, 26 * s, 20 * s, color)
    for dx, dy in ((-26, -22), (0, -30), (26, -22)):
        c.circle(cx + dx * s * flip, cy + dy * s, 11 * s, color)


def draw(c):
    # --- room -------------------------------------------------------------
    c.rect(0, 0, W, 706, WALL)
    c.rect(0, 706, W, H, FLOOR)
    for x in range(90, W, 180):  # quiet wallpaper dots
        for y in range(80, 660, 150):
            c.circle(x + (60 if (y // 150) % 2 else 0), y, 9, WALL_DOT)
    c.rect(0, 688, W, 714, WHITE)            # skirting board
    for y in (790, 890, 980):                # floor boards
        c.rect(0, y, W, y + 5, FLOOR_LINE)
    c.ellipse(512, 892, 478, 118, RUG_EDGE)  # rug
    c.ellipse(512, 892, 452, 104, RUG)

    # --- birthday cake (right): one huge wedge already gone ---------------
    c.ellipse(768, 884, 216, 34, SHADOW)
    c.ellipse(768, 868, 202, 32, (226, 232, 238))  # plate, behind the cake
    # body of the cake
    c.rounded_rect(606, 626, 930, 860, 26, PINK)
    c.rounded_rect(606, 736, 930, 766, 14, PINK_DARK)  # middle stripe
    # top surface
    c.ellipse(768, 630, 162, 50, PINK_LIGHT)
    c.ellipse(768, 624, 146, 42, FROST)
    # one huge wedge is simply GONE from the side facing the cat: a deep
    # triangular notch pointing at the centre, showing the room behind it
    c.polygon([(598, 650), (772, 744), (598, 840)], FLOOR)
    c.polygon([(598, 650), (702, 706), (598, 706)], WALL)
    c.polygon([(598, 840), (712, 776), (598, 800)], RUG)
    # pale cut faces along the two edges of the notch
    c.line(624, 668, 764, 742, 20, FROST)
    c.line(764, 746, 624, 822, 20, (255, 226, 205))
    for x, y in ((668, 692), (716, 716), (668, 800), (716, 772)):
        c.circle(x, y, 7, (250, 205, 130))  # sponge crumbs in the cut
    # frosting drips along the surviving rim
    for x, r in ((782, 20), (848, 26), (906, 20)):
        c.circle(x, 656, r, FROST)
    # cherries that survived, and candles
    for x, y in ((806, 606), (866, 622), (900, 648)):
        c.circle(x, y, 21, RED)
        c.circle(x - 7, y - 7, 6, WHITE)
    for x in (756, 820, 880):
        c.rounded_rect(x - 11, 500, x + 11, 604, 8, TEAL)
        c.line(x - 10, 530, x + 10, 514, 7, WHITE)
        c.line(x - 10, 564, x + 10, 548, 7, WHITE)
        c.ellipse(x, 480, 14, 24, GOLD)       # flame
        c.ellipse(x, 486, 7, 13, (255, 236, 170))

    # --- the cat (left): sitting very, very properly ----------------------
    c.ellipse(352, 916, 212, 34, SHADOW)
    # tail curled up the left side, tip striped, very demure
    c.arc(238, 742, 138, 168, math.radians(78), math.radians(212), 50, INK)
    c.arc(238, 742, 138, 168, math.radians(78), math.radians(212), 40, ORANGE)
    c.arc(238, 742, 138, 168, math.radians(196), math.radians(212), 41,
          ORANGE_DARK)
    c.arc(238, 742, 138, 168, math.radians(172), math.radians(184), 41,
          ORANGE_DARK)
    # haunches and body, dark silhouette first for a bold outline
    c.ellipse(212, 806, 96, 118, INK)
    c.ellipse(492, 806, 96, 118, INK)
    c.ellipse(212, 806, 86, 108, ORANGE)
    c.ellipse(492, 806, 86, 108, ORANGE)
    c.ellipse(352, 706, 178, 222, INK)
    c.ellipse(352, 706, 166, 210, ORANGE)
    c.ellipse(352, 748, 96, 148, CREAM)       # belly
    # front legs pressed neatly together, paws in a row
    for x in (306, 398):
        c.rounded_rect(x - 34, 742, x + 34, 892, 32, INK)
        c.rounded_rect(x - 26, 742, x + 26, 892, 26, ORANGE)
        c.ellipse(x, 896, 44, 26, INK)
        c.ellipse(x, 896, 36, 19, CREAM)
    # ...except the right paw, which is covered in pink frosting
    c.ellipse(398, 896, 38, 21, PINK)
    c.circle(372, 884, 15, PINK)
    c.circle(424, 886, 13, PINK_DARK)
    c.circle(398, 876, 12, PINK_LIGHT)

    # ears
    for sgn in (-1, 1):
        bx = 352 + sgn * 118
        c.polygon([(bx - 78, 330), (bx + sgn * 26, 168), (bx + 84, 318)], INK)
        c.polygon([(bx - 62, 322), (bx + sgn * 22, 192), (bx + 68, 310)],
                  ORANGE)
        c.polygon([(bx - 34, 306), (bx + sgn * 16, 228), (bx + 40, 298)],
                  PINK_LIGHT)
    # head
    c.circle(352, 408, 172, INK)
    c.circle(352, 408, 160, ORANGE)
    c.ellipse(352, 486, 104, 78, CREAM)       # muzzle
    for dx in (-52, 0, 52):                   # forehead stripes
        c.line(352 + dx, 262, 352 + dx, 308, 17, ORANGE_DARK)
    for sgn in (-1, 1):                       # cheek stripes
        c.line(352 + sgn * 148, 430, 352 + sgn * 112, 442, 14, ORANGE_DARK)
        c.ellipse(352 + sgn * 112, 492, 34, 20, (255, 178, 168))  # blush
    # huge innocent eyes, staring straight at the viewer
    for sgn in (-1, 1):
        ex = 352 + sgn * 66
        c.ellipse(ex, 404, 44, 54, WHITE)
        c.ellipse(ex, 408, 27, 38, INK)
        c.circle(ex - 10, 390, 10, WHITE)
        c.circle(ex + 11, 424, 5, WHITE)
        c.arc(ex, 352, 40, 26, math.radians(205), math.radians(335), 9, INK)
    # nose and the smallest possible mouth
    c.polygon([(334, 470), (370, 470), (352, 492)], PINK_DARK)
    c.arc(334, 492, 19, 15, math.radians(15), math.radians(160), 7, INK)
    c.arc(370, 492, 19, 15, math.radians(20), math.radians(165), 7, INK)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -14), (4, 0), (24, 14)):
            c.line(352 + sgn * 62, 486 + dy, 352 + sgn * 196,
                   486 + dy + tilt, 6, INK)
    # one incriminating dab of pink frosting on the right whiskers
    c.circle(520, 492, 17, PINK)
    c.circle(506, 478, 11, PINK_LIGHT)
    c.circle(534, 506, 10, PINK_DARK)
    c.ellipse(522, 520, 7, 13, PINK)
    # collar and bell: a respectable cat
    c.arc(352, 548, 118, 62, math.radians(18), math.radians(162), 26, TEAL)
    c.circle(352, 612, 24, GOLD)
    c.circle(352, 620, 6, INK)
    # halo, floating just so, with two sparkles of pure innocence
    c.ellipse(352, 168, 112, 30, GOLD)
    c.ellipse(352, 168, 84, 17, WALL)
    for x, y, s in ((196, 128, 22), (516, 112, 17)):
        c.polygon([(x, y - s), (x + s // 4, y - s // 4), (x + s, y),
                   (x + s // 4, y + s // 4), (x, y + s),
                   (x - s // 4, y + s // 4), (x - s, y),
                   (x - s // 4, y - s // 4)], GOLD)

    # --- the evidence, drawn last so nothing hides it: big pink pawprints
    # across the rug, from the cake straight to the cat's frosting paw -----
    trail = [(692, 922, 1.15, 1), (612, 952, 1.1, -1), (534, 924, 1.15, 1),
             (466, 948, 1.05, -1)]
    for x, y, s, flip in trail:
        pawprint(c, x, y, s, PINK_DARK, flip)
    for x, y, r in ((726, 896, 9), (648, 916, 7), (574, 918, 6),
                    (502, 916, 8), (438, 920, 6)):  # crumbs
        c.circle(x, y, r, (214, 150, 90))


def downsample(c):
    out = bytearray(W * H * 3)
    src, stride = c.px, SW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i = r0 + 6 * x
            j = r1 + 6 * x
            out[o] = (src[i] + src[i + 3] + src[j] + src[j + 3]) >> 2
            out[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4]) >> 2
            out[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5]) >> 2
            o += 3
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    canvas = Canvas()
    draw(canvas)
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", downsample(canvas))


if __name__ == "__main__":
    main()
