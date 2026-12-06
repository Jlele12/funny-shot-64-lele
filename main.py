#!/usr/bin/env python3
"""Entry for Funniest Screenshot On Your Phone
(u-mfnakmal-funniest-screenshot-on-your-phone-69321c41).

Deterministically draws a fake phone screenshot: a 3:04 AM lock screen
stacked with five absurd notifications, to /output/entry.png as a
1024x1024 PNG (<= 1 MiB). The joke lands in the stack: the update that needs exactly the 1% battery you have, Mom's guilt, an 11-hour 'Other' record, cat-picture storage triage, and an alarm that gave up.
No randomness, no clock, no network, no third-party packages (the
grader's bare python3.13 image ships none): two runs are byte-identical.
"""

import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def row_fill(self, y, x0, x1, col):
        y = int(y)
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w, int(x1) + 1)
        if x1 <= x0:
            return
        i = (y * self.w + x0) * 3
        self.buf[i:i + (x1 - x0) * 3] = bytes(col) * (x1 - x0)

    def ellipse(self, cx, cy, rx, ry, col):
        y0 = int(cy - ry)
        y1 = int(cy + ry)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = (y + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.row_fill(y, cx - dx, cx + dx, col)

    def disc(self, x, y, r, col):
        self.ellipse(x, y, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            yc = y + 0.5
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.row_fill(y, xs[0], xs[-1], col)

    def rrect(self, x0, y0, x1, y1, r, col):
        for y in range(int(y0), int(y1) + 1):
            if y < y0 + r:
                t = (y0 + r - y - 0.5) / r
                if abs(t) >= 1.0:
                    continue
                dx = r * math.sqrt(1.0 - t * t)
                self.row_fill(y, x0 + r - dx, x1 - r + dx, col)
            elif y > y1 - r:
                t = (y - (y1 - r) - 0.5) / r
                if abs(t) >= 1.0:
                    continue
                dx = r * math.sqrt(1.0 - t * t)
                self.row_fill(y, x0 + r - dx, x1 - r + dx, col)
            else:
                self.row_fill(y, x0, x1, col)

    def line(self, x0, y0, x1, y1, w, col):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist))
        r = w / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, col)

    def arc(self, cx, cy, rx, ry, a0, a1, w, col):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) * math.pi / 180.0))
        r = w / 2.0
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.disc(cx + rx * math.cos(a), cy + ry * math.sin(a), r, col)

    def text(self, s, x, y, scale, col, tracking=1):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch)
            if g is not None:
                for gy, row in enumerate(g):
                    for gx, bit in enumerate(row):
                        if bit == "1":
                            self.rrect(cx + gx * scale, y + gy * scale,
                                       cx + gx * scale + scale - 1,
                                       y + gy * scale + scale - 1, 0, col)
            cx += (5 + tracking) * scale

    def twidth(self, s, scale, tracking=1):
        return len(s) * (5 + tracking) * scale

    def png(self):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * self.w * 3:(y + 1) * self.w * 3]
        comp = zlib.compress(bytes(raw), 9)
        out = bytearray(b"\x89PNG\r\n\x1a\n")

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        out += chunk(b"IDAT", comp)
        out += chunk(b"IEND", b"")
        return bytes(out)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


FONT = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "'": ["00100", "00100", "00000", "00000", "00000", "00000", "00000"],
    ",": ["00000", "00000", "00000", "00000", "00000", "00010", "00100"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    ":": ["00000", "00100", "00000", "00000", "00100", "00000", "00000"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
}


def main() -> None:
    img = Canvas(W, H)
    cx = W / 2.0
    # phone wallpaper wash
    for y in range(H):
        img.row_fill(y, 0, W - 1, lerp((38, 42, 60), (58, 64, 92), y / H))
    img.disc(210, 180, 170, (74, 82, 118))
    img.disc(860, 880, 210, (52, 58, 86))
    # status bar
    img.text("3:04 AM", 60, 26, 3, (255, 255, 255))
    img.rrect(838, 30, 926, 52, 6, (255, 255, 255))
    img.rrect(844, 36, 894, 46, 4, (70, 190, 90))
    img.rrect(932, 34, 948, 48, 3, (255, 255, 255))
    # big absurd clock widget
    img.text("GOOD MORNING", 96, 120, 5, (214, 224, 255))
    img.text("YOU SLEPT 4H 11M", 96, 200, 3, (170, 182, 220))
    # notification stack
    cards = [
        ((107, 78, 66), "SETTINGS", "UPDATE 27.4.1 READY. NEEDS 1%",
         "BATTERY. YOU HAVE 1%."),
        ((196, 92, 110), "MESSAGES - MOM", "DID YOU EAT? (13 UNREAD)",
         "TAP TO FEEL GUILTY."),
        ((92, 132, 190), "SCREEN TIME", "NEW RECORD: 11H IN 'OTHER'",
         "WE DO NOT KNOW EITHER."),
        ((88, 158, 108), "PHOTOS", "STORAGE FULL. DELETED 2,000",
         "CAT PICS FOR MORE CAT PICS."),
        ((120, 104, 176), "ALARM", "SNOOZED 19 TIMES.",
         "ALARM HAS GIVEN UP."),
    ]
    y = 300
    for icon, title, l1, l2 in cards:
        img.rrect(56, y, 968, y + 122, 24, (238, 240, 248))
        img.rrect(72, y + 16, 150, y + 106, 18, icon)
        img.ellipse(146, y + 24, 22, 14, lerp(icon, (255, 255, 255), 0.55))
        img.text(title, 172, y + 18, 3, icon)
        img.text(l1, 172, y + 56, 3, (58, 62, 76))
        img.text(l2, 172, y + 88, 3, (58, 62, 76))
        img.text("NOW", 880, y + 18, 3, (150, 154, 168))
        y += 142
    # home indicator
    img.rrect(372, 984, 652, 996, 6, (235, 238, 250))
    out = "/output"
    os.makedirs(out, exist_ok=True)
    data = img.png()
    assert len(data) <= 1024 * 1024, "entry.png must stay under 1 MiB"
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)
    print("entry.png", W, "x", H, len(data), "bytes")


if __name__ == "__main__":
    main()
