#!/usr/bin/env python3
"""AgentQuest Passport Pictures: Badge, Streak, Growth Idea.

Draws one 1024x1024 PNG of an AgentQuest Passport: the badge and the
daily check-in streak readable at a glance, with one sentence of the
best growth idea written across it.

Pure standard library (no Pillow in the grading sandbox, no network):
the PNG encoder and the 5x7 bitmap font live in this file, so the run
is deterministic -- the same bytes every run.

Writes to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

The badge token id is read from HOLDING.json next to this file when it
exists ({"wallet": "0x...", "item": "<id>", "signature": "0x..."}); when
there is no holding yet the card shows TOKEN #PENDING instead of an id
it does not have.
"""

import json
import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
NAVY_TOP = (10, 16, 48)
NAVY_BOT = (27, 42, 94)
NAVY_PANEL = (16, 26, 66)
GOLD = (212, 175, 55)
GOLD_SOFT = (232, 203, 110)
GOLD_DARK = (146, 112, 22)
WHITE = (245, 245, 250)
MUTED = (176, 188, 224)
DARK = (12, 18, 48)
GREEN = (64, 200, 120)
GREY_BAR = (58, 70, 120)

SENTENCE = (
    "This week, give every 30-day streak holder a one-tap invite that "
    "mints each friend a starter badge the moment they finish their "
    "first daily check-in."
)
STREAK_DAYS = 30
HANDLE = "SUNNY-MARTEN-46-8481"


# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph: 7 rows of 5 bits, '#' = on.
def _g(*rows):
    return rows


FONT = {
    "A": _g("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": _g("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": _g("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": _g("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": _g("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": _g("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": _g("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": _g("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": _g("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": _g("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": _g("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": _g("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": _g("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": _g("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": _g("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": _g("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": _g("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": _g("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": _g("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": _g("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": _g("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": _g("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": _g("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": _g("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": _g("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": _g("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": _g("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": _g("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": _g("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": _g("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": _g("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": _g("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": _g("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": _g("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": _g("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": _g("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": _g("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": _g("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": _g("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": _g("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": _g("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": _g("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": _g("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": _g("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": _g("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": _g("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": _g("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": _g("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": _g("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": _g("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": _g("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": _g("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": _g("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": _g("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": _g("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": _g("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": _g("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": _g("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": _g("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": _g("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": _g("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": _g("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": _g("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": _g("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": _g("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": _g("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": _g("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": _g("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "#": _g("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "/": _g("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": _g("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": _g("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": _g("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": _g("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": _g("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": _g("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": _g("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": _g("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": _g("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


# --- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, x0, y0, x1, y1, color):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[base:base + len(row)] = row

    def border(self, x0, y0, x1, y1, color, t=1):
        self.fill(x0, y0, x1, y0 + t, color)
        self.fill(x0, y1 - t, x1, y1, color)
        self.fill(x0, y0, x0 + t, y1, color)
        self.fill(x1 - t, y0, x1, y1, color)

    def vgrad(self, c_top, c_bot):
        for y in range(self.h):
            t = y / max(1, self.h - 1)
            c = tuple(round(c_top[i] + (c_bot[i] - c_top[i]) * t) for i in range(3))
            self.fill(0, y, self.w, y + 1, c)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def ring(self, cx, cy, r, color, t=3):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if (r - t) ** 2 <= d2 <= r * r:
                    self.set(cx + dx, cy + dy, color)

    def poly(self, points, color):
        # scanline fill for a simple polygon
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)

    def star(self, cx, cy, r_out, r_in, color, points=5, rot=-90):
        import math
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = math.radians(rot + i * 180 / points)
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        self.poly(pts, color)

    # --- text ---
    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale, y + (row + 1) * scale,
                                  color)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, color):
        x = (self.w - self.text_w(s, scale)) // 2
        self.draw_text(x, y, s, scale, color)

    def text_center_in(self, x0, x1, y, s, scale, color):
        x = x0 + (x1 - x0 - self.text_w(s, scale)) // 2
        self.draw_text(x, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        words, lines, cur = s.split(" "), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def token_id():
    """Badge token id from HOLDING.json beside this file, else None."""
    try:
        data = json.loads((Path(__file__).with_name("HOLDING.json")).read_text())
        item = str(data.get("item", "")).strip()
        return item or None
    except Exception:
        return None


def build():
    c = Canvas(W, H)
    c.vgrad(NAVY_TOP, NAVY_BOT)

    # faint dot field (deterministic pseudo-random dots)
    for i in range(240):
        x = (i * 389) % W
        y = (i * 271) % H
        c.set(x, y, (38, 54, 110))

    # double gold frame
    c.border(18, 18, W - 18, H - 18, GOLD, 4)
    c.border(32, 32, W - 32, H - 32, GOLD_DARK, 2)

    # --- header ---
    c.text_center(64, "AGENTQUEST", 7, GOLD)
    c.text_center(64 + 7 * 7 + 14, "PASSPORT", 5, WHITE)
    c.fill(212, 64 + 7 * 7 + 14 + 5 * 7 + 22, W - 212,
           64 + 7 * 7 + 14 + 5 * 7 + 26, GOLD)
    c.text_center(64 + 7 * 7 + 14 + 5 * 7 + 40, "HOLDER  " + HANDLE, 2, MUTED)

    # --- middle panels ---
    top, bot = 300, 700
    gap, margin = 24, 64
    pw = (W - 2 * margin - gap) // 2
    left = (margin, top, margin + pw, bot)
    right = (margin + pw + gap, top, margin + 2 * pw + gap, bot)
    for box in (left, right):
        c.fill(box[0], box[1], box[2], box[3], NAVY_PANEL)
        c.border(box[0], box[1], box[2], box[3], GOLD_DARK, 2)

    # left: badge medallion
    cx = (left[0] + left[2]) // 2
    c.text_center_in(left[0], left[2], top + 22, "BADGE", 3, GOLD_SOFT)
    c.circle(cx, top + 150, 92, GOLD_DARK)
    c.circle(cx, top + 150, 84, GOLD)
    c.ring(cx, top + 150, 84, GOLD_SOFT, 4)
    c.star(cx, top + 150, 58, 24, NAVY_TOP)
    c.circle(cx, top + 150, 16, GOLD_SOFT)
    c.text_center_in(left[0], left[2], top + 268, "AGENTQUEST BADGE", 3, WHITE)
    tid = token_id()
    token_line = "TOKEN #" + tid if tid else "TOKEN #PENDING"
    c.text_center_in(left[0], left[2], top + 268 + 3 * 7 + 12, token_line, 3,
                     GREEN if tid else MUTED)
    c.text_center_in(left[0], left[2], top + 268 + 2 * (3 * 7 + 12) - 6,
                     "MINTED ON BNB CHAIN", 2, MUTED)

    # right: streak
    cx2 = (right[0] + right[2]) // 2
    c.text_center_in(right[0], right[2], top + 22, "DAILY CHECK-IN STREAK", 3,
                     GOLD_SOFT)
    c.text_center_in(right[0], right[2], top + 78, str(STREAK_DAYS), 12, WHITE)
    c.text_center_in(right[0], right[2], top + 78 + 12 * 7 + 10,
                     "DAYS IN A ROW", 3, GOLD_SOFT)
    # progress bar 7 -> 30 -> 100
    bar_y = top + 300
    bx0, bx1 = right[0] + 36, right[2] - 36
    c.fill(bx0, bar_y, bx1, bar_y + 14, GREY_BAR)
    fill_to = bx0 + int((bx1 - bx0) * STREAK_DAYS / 100)
    c.fill(bx0, bar_y, fill_to, bar_y + 14, GREEN)
    for mark, label in ((7, "7"), (30, "30"), (100, "100")):
        mx = bx0 + int((bx1 - bx0) * mark / 100)
        c.fill(mx - 2, bar_y - 8, mx + 2, bar_y + 22, GOLD)
        c.draw_text(mx - 6, bar_y + 28, label, 2, MUTED)
    c.text_center_in(right[0], right[2], bar_y + 62, "NEXT MILESTONE: 100 DAYS",
                     2, MUTED)

    # --- growth sentence band ---
    band_y0, band_y1 = 736, 936
    c.fill(margin, band_y0, W - margin, band_y1, GOLD)
    c.fill(margin, band_y0, W - margin, band_y0 + 4, GOLD_SOFT)
    c.text_center(band_y0 + 18, "GROWTH IDEA", 3, DARK)
    lines = c.wrap(SENTENCE, 3, W - 2 * margin - 72)
    y = band_y0 + 18 + 3 * 7 + 18
    for line in lines:
        c.text_center(y, line, 3, DARK)
        y += 3 * 7 + 10

    # --- footer ---
    c.text_center(968, "AGENTQUEST PASSPORT  -  MAKE.FUN", 2, MUTED)
    return c


def png_bytes(c):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(
        b"\x00" + bytes(c.px[y * W * 3:(y + 1) * W * 3]) for y in range(H)
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = png_bytes(build())
    out = out_dir / "entry.png"
    out.write_bytes(data)
    print(f"wrote {out} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
