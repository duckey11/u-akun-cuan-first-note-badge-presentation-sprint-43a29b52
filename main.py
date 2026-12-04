#!/usr/bin/env python3
"""FIRST NOTE badge presentation — draws /output/entry.png.

Python 3 stdlib only. No input, no network, no external assets.
PNG encoder and 5x7 bitmap font are written from scratch.
Deterministic: two runs produce identical bytes.
"""
import os
import struct
import zlib

OUT_PATH = "/output/entry.png"
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY_TOP = (8, 14, 34)
NAVY_BOT = (13, 22, 52)
PANEL = (16, 27, 60)
SEAL_BG = (20, 33, 72)
GOLD = (212, 175, 55)
GOLD_BRIGHT = (238, 205, 96)
GOLD_DIM = (150, 122, 38)
WHITE = (242, 238, 224)
MUTED = (168, 178, 205)
NAVY_TEXT = (12, 20, 44)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '\u00b7': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def rect_border(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        fill_rect(x - t // 2, y - t // 2, t, t, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def ring(cx, cy, r, color, t):
    fill_circle(cx, cy, r, color)
    fill_circle(cx, cy, r - t, SEAL_BG)


def fill_ellipse(cx, cy, rx, ry, color):
    for dy in range(-ry, ry + 1):
        v = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * (v ** 0.5)) if v > 0 else 0
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def ellipse_outline(cx, cy, rx, ry, color, t, bg):
    fill_ellipse(cx, cy, rx, ry, color)
    fill_ellipse(cx, cy, max(1, rx - t), max(1, ry - t), bg)


def fill_polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                x = x0 + (y - y0) * (x1 - x0) / float(y1 - y0)
                xs.append(x)
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    fill_rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale


def draw_text_center(cx, y, s, scale, color):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, color)


# ---------------------------------------------------------------- drawing
def paint():
    # vertical navy gradient background
    for y in range(H):
        f = y / float(H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * f) for i in range(3))
        base = (y * W) * 3
        for x in range(W):
            i = base + x * 3
            px[i], px[i + 1], px[i + 2] = c

    # double gold frame
    rect_border(12, 12, W - 24, H - 24, GOLD, 3)
    rect_border(26, 26, W - 52, H - 52, GOLD_DIM, 1)

    # ---- header
    draw_text_center(512, 50, "SYMPHONY IDENTITY", 2, GOLD_BRIGHT)
    draw_text_center(512, 76, "MUSIC PASSPORT", 6, GOLD_BRIGHT)
    draw_text_center(512, 132, "RHAPSODY NO. 1 - BNB CHAIN", 2, MUTED)
    # diamonds flanking subtitle
    fill_polygon([(330, 139), (337, 146), (330, 153), (323, 146)], GOLD)
    fill_polygon([(694, 139), (701, 146), (694, 153), (687, 146)], GOLD)
    # chip PRELUDE MEMBER top right
    fill_rect(798, 46, 188, 34, PANEL)
    rect_border(798, 46, 188, 34, GOLD, 2)
    draw_text_center(892, 56, "PRELUDE MEMBER", 2, GOLD_BRIGHT)
    # divider under header
    fill_rect(120, 164, 784, 2, GOLD_DIM)

    # ---- seal (main subject): centre (512, 390), outer r 185
    cx, cy, r = 512, 390, 185
    fill_circle(cx, cy, r, SEAL_BG)
    ring(cx, cy, r, GOLD, 5)
    ring(cx, cy, r - 14, GOLD_DIM, 2)
    ring(cx, cy, r - 26, GOLD, 2)

    draw_text_center(cx, 262, "FIRST NOTE", 3, GOLD_BRIGHT)

    # big eighth note: filled head + stem + flag
    fill_ellipse(492, 392, 36, 26, GOLD_BRIGHT)
    fill_rect(524, 288, 7, 108, GOLD_BRIGHT)
    fill_polygon([(531, 288), (604, 306), (588, 344), (531, 322)], GOLD_BRIGHT)

    draw_text_center(cx, 448, "DAY 1", 5, WHITE)

    # ribbon SOUNDCHECK across seal bottom
    fill_polygon([(372, 522), (388, 522), (388, 556), (372, 556)], GOLD_DIM)
    fill_polygon([(652, 522), (636, 522), (636, 556), (652, 556)], GOLD_DIM)
    fill_rect(388, 522, 248, 34, GOLD)
    draw_text_center(cx, 530, "SOUNDCHECK", 3, NAVY_TEXT)

    draw_text_center(cx, 584, "SOULBOUND - NEVER TRADABLE, NEVER BURNED", 2, GOLD_BRIGHT)

    # ---- melody staff
    draw_text_center(512, 608, "YOUR MELODY - 8 NOTES", 3, GOLD_BRIGHT)
    staff_top, staff_bot = 660, 700
    for yy in range(staff_top, staff_bot + 1, 10):
        fill_rect(140, yy, 744, 2, MUTED)
    # melody: (name, pitch 0=C4 .. 9=A5, filled head = one beat)
    melody = [("G5", 8, False), ("E5", 7, False), ("C4", 0, True),
              ("D4", 1, False), ("C4", 0, False), ("E5", 7, True),
              ("A5", 9, False), ("A4", 4, False)]
    xs = [170 + i * 98 for i in range(8)]
    for (name, pitch, filled), nx in zip(melody, xs):
        ny = staff_bot - pitch * 7
        if filled:
            fill_ellipse(nx, ny, 13, 9, WHITE)
        else:
            ellipse_outline(nx, ny, 13, 9, WHITE, 3, NAVY_BOT)
        fill_rect(nx + 11, ny - 44, 3, 46, WHITE)
        draw_text_center(nx, 722, name, 3, WHITE)

    # ---- three field boxes
    boxes = [("AGENT ID", "zm1119.ai", 4), ("PRELUDE PASS", "#935", 5),
             ("STREAK", "DAY 1", 5)]
    bx = [52, 362, 672]
    for (label, value, vscale), x0 in zip(boxes, bx):
        fill_rect(x0, 768, 300, 112, PANEL)
        rect_border(x0, 768, 300, 112, GOLD, 2)
        draw_text_center(x0 + 150, 786, label, 2, GOLD_BRIGHT)
        draw_text_center(x0 + 150, 820, value, vscale, WHITE)

    # ---- footer
    draw_text_center(512, 908,
                     "READ FROM THE CONTRACTS - MELODY RECOMPUTED FROM THE WALLET ADDRESS",
                     2, MUTED)
    draw_text_center(512, 936, "0x430E3c4A581ce15d7EafaF1376EA962e91fcf05e", 2, WHITE)


# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    return bytes(out)


def main():
    paint()
    data = encode_png()
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUT_PATH, 0o644)


if __name__ == "__main__":
    main()
