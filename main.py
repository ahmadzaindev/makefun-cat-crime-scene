#!/usr/bin/env python3
"""Cat crime scene, wordless comedy: one square picture, no text.

Stdlib-only renderer (the grader has no Pillow): shapes drawn on a
2x supersampled canvas with scanline fills, downsampled for clean
edges, encoded as PNG with zlib + struct. The gag in three seconds:
a grey cat sits proudly, eyes closed in smug innocence, beside a
huge overturned flowerpot; soil paw prints lead from the wreckage
straight to its paws, plain yellow evidence markers dot the floor,
and striped crime tape crosses the foreground. Not one letter.
Writes /output/entry.png (MAKEFUN_OUTPUT_DIR if set), plus a
best-effort local entry.png copy.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2

WALL = (205, 232, 220)
WALL_DARK = (178, 214, 198)
FLOOR = (196, 150, 105)
FLOOR_DARK = (172, 126, 84)
RUG = (214, 96, 96)
RUG_DARK = (188, 74, 78)
CAT = (130, 140, 155)
CAT_DARK = (96, 106, 122)
CREAM = (245, 246, 248)
PINK = (244, 160, 170)
POT = (196, 96, 58)
POT_DARK = (164, 74, 42)
SOIL = (84, 58, 38)
SOIL_LIGHT = (112, 82, 54)
LEAF = (74, 158, 86)
LEAF_DARK = (52, 128, 66)
TAPE = (250, 205, 55)
INK = (40, 38, 42)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.w = W * SS
        self.h = H * SS
        self.px = bytearray(self.w * self.h * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        row = (y * self.w + x0) * 3
        self.px[row:row + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(y * SS, (y + h) * SS):
            self._span(yy, x * SS, (x + w) * SS - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / ry
            half = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
            self._span(yy, cx - half, cx + half, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, int(nodes[i]), int(nodes[i + 1]), color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            self.circle(int(x0 + (x1 - x0) * t),
                        int(y0 + (y1 - y0) * t), width, color)

    def arc(self, cx, cy, rx, ry, start, end, width, color):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            p = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def paw(canvas, cx, cy, scale, color):
    canvas.ellipse(cx, cy, int(26 * scale), int(20 * scale), color)
    for dx, dy in ((-30, -22), (-10, -32), (12, -32), (30, -20)):
        canvas.ellipse(cx + int(dx * scale), cy + int(dy * scale),
                       int(10 * scale), int(13 * scale), color)


def marker(canvas, cx, cy):
    """A plain yellow evidence tent marker. No numbers, no letters."""
    canvas.polygon([(cx - 42, cy), (cx, cy - 74), (cx + 42, cy)], TAPE)
    canvas.polygon([(cx, cy - 74), (cx + 42, cy), (cx + 14, cy)],
                   (222, 172, 38))


def draw():
    c = Canvas()
    # Mint wall with two picture frames, wooden floor, round rug.
    c.rect(0, 0, W, H, WALL)
    c.rect(0, 680, W, H - 680, FLOOR)
    for y in (750, 830, 910, 980):
        c.rect(0, y, W, 6, FLOOR_DARK)
    c.rect(90, 90, 210, 260, WHITE)
    c.rect(110, 110, 170, 220, (250, 214, 150))
    c.circle(195, 195, 52, (244, 160, 90))
    c.polygon([(110, 330), (195, 240), (280, 330)], LEAF)
    c.rect(730, 80, 200, 200, WHITE)
    c.rect(748, 98, 164, 164, (178, 222, 235))
    c.ellipse(830, 180, 58, 42, WHITE)
    c.ellipse(880, 205, 44, 30, WHITE)
    c.ellipse(512, 885, 470, 120, RUG)
    c.ellipse(512, 885, 390, 92, RUG_DARK)
    c.ellipse(512, 885, 310, 68, RUG)

    # Soil spill and the sprawled plant, right side, drawn before
    # the pot so the pot lies in its own wreckage.
    c.ellipse(740, 870, 260, 70, SOIL)
    c.ellipse(610, 830, 140, 48, SOIL_LIGHT)
    c.ellipse(880, 905, 150, 44, SOIL_LIGHT)
    for cx, cy, r in ((520, 880, 15), (960, 820, 13), (660, 930, 11),
                      (840, 790, 10), (575, 790, 9)):
        c.circle(cx, cy, r, SOIL)
    # Leaves flopped across the soil, stem snapped.
    c.line(760, 800, 600, 745, 9, LEAF_DARK)
    for cx, cy, rx, ry in ((585, 735, 62, 30), (650, 775, 55, 26),
                           (905, 745, 66, 30), (845, 800, 52, 24),
                           (955, 805, 48, 24)):
        c.ellipse(cx, cy, rx, ry, LEAF)
    c.line(800, 795, 920, 760, 9, LEAF_DARK)
    # One broken shard, well away from the pot.
    c.polygon([(520, 925), (600, 905), (575, 955)], POT)
    c.polygon([(520, 925), (600, 905), (560, 930)], POT_DARK)

    # The overturned flowerpot: huge, on its side, mouth spilling.
    c.polygon([(700, 615), (920, 695), (880, 860), (700, 825)], POT)
    c.ellipse(700, 720, 46, 105, POT_DARK)
    c.ellipse(700, 720, 32, 84, SOIL)
    c.polygon([(862, 682), (920, 695), (880, 860), (828, 850)], POT_DARK)
    c.polygon([(735, 630), (775, 642), (762, 838), (728, 826)],
              (214, 118, 76))
    # Soil pouring from the mouth.
    c.polygon([(672, 760), (712, 765), (690, 870), (640, 865)], SOIL)

    # The suspect: grey cat, chest out, sitting very proudly.
    c.ellipse(330, 930, 235, 48, FLOOR_DARK)
    # Tail raised high behind, striped, entirely unbothered.
    c.arc(150, 640, 95, 240, 95, 265, 30, CAT)
    c.arc(150, 640, 95, 240, 150, 172, 32, CAT_DARK)
    c.arc(150, 640, 95, 240, 205, 226, 32, CAT_DARK)
    c.ellipse(330, 700, 205, 245, CAT)
    c.ellipse(330, 735, 118, 175, CREAM)
    c.ellipse(195, 865, 95, 75, CAT)
    c.ellipse(465, 865, 95, 75, CAT)
    c.rect(278, 705, 48, 205, CAT)
    c.rect(340, 705, 48, 205, CAT)
    c.ellipse(302, 918, 50, 29, CREAM)
    c.ellipse(364, 918, 50, 29, CREAM)
    # Soil on both front paws. The evidence is not subtle.
    c.ellipse(302, 926, 36, 18, SOIL)
    c.ellipse(364, 926, 30, 16, SOIL_LIGHT)
    # Head held high.
    c.polygon([(205, 315), (238, 145), (335, 250)], CAT)
    c.polygon([(455, 315), (422, 145), (325, 250)], CAT)
    c.polygon([(228, 288), (248, 195), (308, 252)], PINK)
    c.polygon([(432, 288), (412, 195), (352, 252)], PINK)
    c.circle(330, 405, 192, CAT)
    for dx in (-62, 0, 62):
        c.line(330 + dx, 228, 330 + dx, 285, 10, CAT_DARK)
    c.ellipse(330, 492, 105, 76, CREAM)
    c.polygon([(305, 458), (355, 458), (330, 488)], PINK)
    # Smug closed-eye smile: proud, not sorry.
    c.arc(262, 400, 42, 30, 15, 165, 8, INK)
    c.arc(398, 400, 42, 30, 15, 165, 8, INK)
    c.arc(330, 492, 52, 36, 25, 155, 7, INK)
    c.ellipse(205, 478, 36, 22, PINK)
    c.ellipse(455, 478, 36, 22, PINK)
    for dy in (-16, 0, 16):
        c.line(238, 478 + dy, 105, 462 + dy * 2, 4, WHITE)
        c.line(422, 478 + dy, 555, 462 + dy * 2, 4, WHITE)
    # A single leaf stuck on its head, unnoticed.
    c.ellipse(405, 238, 46, 20, LEAF)
    c.line(368, 248, 442, 228, 4, LEAF_DARK)

    # Soil paw prints: from the pot, directly to the cat.
    paw(c, 640, 905, 0.85, SOIL)
    paw(c, 560, 855, 0.85, SOIL)
    paw(c, 490, 905, 0.85, SOIL)
    # Evidence markers, carefully placed by nobody.
    marker(c, 905, 955)
    marker(c, 585, 770)
    marker(c, 120, 955)

    # Striped crime tape across the foreground, wordless.
    c.polygon([(0, 965), (1024, 915), (1024, 972), (0, 1024)], TAPE)
    for x in range(-40, 1080, 110):
        y_top = 965 - int(x * 50 / 1024)
        c.polygon([(x, y_top + 59), (x + 42, y_top + 57),
                   (x + 84, y_top), (x + 42, y_top + 2)], INK)
    return c


def downsample(canvas):
    src, sw = canvas.px, canvas.w
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * sw + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return bytes(out)


def encode_png(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) +
            chunk(b"IEND", b""))


def main():
    png = encode_png(downsample(draw()))
    assert len(png) <= 1048576, len(png)
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    # Local copy is best-effort only: the grader mounts the repo
    # read-only, so a failure here must never fail the run.
    try:
        with open(os.path.join(here, "entry.png"), "wb") as fh:
            fh.write(png)
    except OSError:
        pass
    print(f"wrote {len(png)} bytes, {W}x{H} -> {path}")


if __name__ == "__main__":
    main()
