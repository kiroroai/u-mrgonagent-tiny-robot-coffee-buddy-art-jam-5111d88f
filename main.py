#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy - "First sip, eyes closed."

Draws one 1024x1024 PNG of a tiny round-headed robot holding a warm cup
of coffee with both hands, eyes closed in contentment, gentle steam rising
into a small heart. Python stdlib only, fully deterministic (no random,
no clock, no network). Writes /output/entry.png.

Design read: a square game-icon illustration for a cozy indie-game art
director judge. Warm morning light, dial ENERGY 2 / RHYTHM 1 / MOTION 1.
Palette (R-29: 2 cores + 1 accent): warm cream background, milk-chocolate
browns, one soft-orange accent family (antenna ball + cup). One focal
point only: robot + cup, centered. No text, no second object, no grid,
no glow-everywhere: a single soft warm glow top-left (morning light,
hierarchy) and one soft halo behind the subject (lifts the focal point).
Soft edges, no harsh outlines.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def hx(s):
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def lerp(a, b, t):
    return (
        int(a[0] + (b[0] - a[0]) * t + 0.5),
        int(a[1] + (b[1] - a[1]) * t + 0.5),
        int(a[2] + (b[2] - a[2]) * t + 0.5),
    )


def blend_px(x, y, r, g, b, a):
    if a <= 0.0 or x < 0 or x >= W or y < 0 or y >= H:
        return
    i = (y * W + x) * 3
    if a >= 1.0:
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    else:
        buf[i] = int(buf[i] + (r - buf[i]) * a + 0.5)
        buf[i + 1] = int(buf[i + 1] + (g - buf[i + 1]) * a + 0.5)
        buf[i + 2] = int(buf[i + 2] + (b - buf[i + 2]) * a + 0.5)


def hline(x0f, x1f, y, color, a=1.0):
    """Fill the horizontal span [x0f, x1f] on row y, AA on fractional edges."""
    if y < 0 or y >= H or a <= 0.0:
        return
    x0f = max(x0f, 0.0)
    x1f = min(x1f, float(W))
    if x1f <= x0f:
        return
    r, g, b = color
    lo = int(math.floor(x0f))
    hi = int(math.floor(x1f))
    if lo == hi:
        blend_px(lo, y, r, g, b, a * (x1f - x0f))
        return
    # left edge pixel
    blend_px(lo, y, r, g, b, a * (lo + 1 - x0f))
    # solid interior
    i0 = (y * W + lo + 1) * 3
    i1 = (y * W + hi) * 3
    if a >= 1.0:
        for i in range(i0, i1, 3):
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
    else:
        for i in range(i0, i1, 3):
            buf[i] = int(buf[i] + (r - buf[i]) * a + 0.5)
            buf[i + 1] = int(buf[i + 1] + (g - buf[i + 1]) * a + 0.5)
            buf[i + 2] = int(buf[i + 2] + (b - buf[i + 2]) * a + 0.5)
    # right edge pixel
    if hi < W:
        blend_px(hi, y, r, g, b, a * (x1f - hi))


def fill_ellipse(cx, cy, rx, ry, c_top, c_bottom=None, a=1.0):
    if c_bottom is None:
        c_bottom = c_top
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(H - 1, int(math.ceil(cy + ry)))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) >= 1.0:
            continue
        hw = rx * math.sqrt(1.0 - dy * dy)
        t = (y - (cy - ry)) / (2.0 * ry)
        hline(cx - hw, cx + hw, y, lerp(c_top, c_bottom, t), a)


def fill_rrect(x0, y0, x1, y1, rad, c_top, c_bottom=None, a=1.0):
    if c_bottom is None:
        c_bottom = c_top
    rad = min(rad, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
    for y in range(max(0, int(math.floor(y0))), min(H - 1, int(math.ceil(y1))) + 1):
        t = (y - y0) / max(1.0, (y1 - y0))
        col = lerp(c_top, c_bottom, t)
        if y + 0.5 < y0 + rad:
            dy = (y + 0.5 - (y0 + rad)) / rad
            hw = rad * math.sqrt(max(0.0, 1.0 - dy * dy))
            hline(x0 + rad - hw, x1 - rad + hw, y, col, a)
        elif y + 0.5 > y1 - rad:
            dy = (y + 0.5 - (y1 - rad)) / rad
            hw = rad * math.sqrt(max(0.0, 1.0 - dy * dy))
            hline(x0 + rad - hw, x1 - rad + hw, y, col, a)
        else:
            hline(x0, x1, y, col, a)


def stroke_bezier(p0, p1, p2, width, color, a=1.0, steps=40):
    """Thick quadratic bezier stroke, drawn as overlapping circles."""
    r = width / 2.0
    for s in range(steps + 1):
        t = s / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        fill_ellipse(x, y, r, r, color, color, a)


def stroke_arc(cx, cy, r, a0_deg, a1_deg, width, color, a=1.0):
    """Thick circular arc stroke (angles in degrees, 0 = right, 90 = down)."""
    rad = width / 2.0
    span = a1_deg - a0_deg
    steps = max(8, int(abs(span) / 4.0))
    for s in range(steps + 1):
        ang = math.radians(a0_deg + span * s / steps)
        x = cx + r * math.cos(ang)
        y = cy + r * math.sin(ang)
        fill_ellipse(x, y, rad, rad, color, color, a)


def soft_disc(cx, cy, rx, ry, color, peak_a, layers=28):
    """Smooth radial falloff: many concentric ellipses, tiny alpha steps,
    so no visible ring edge (the v1 two-layer halo showed a hard band)."""
    for i in range(layers, 0, -1):
        t = i / layers
        fill_ellipse(cx, cy, rx * t, ry * t, color, color,
                     peak_a / layers)


def fill_triangle(p0, p1, p2, color, a=1.0):
    ys = sorted([p0[1], p1[1], p2[1]])
    y0 = max(0, int(math.floor(ys[0])))
    y1 = min(H - 1, int(math.ceil(ys[2])))
    pts = [p0, p1, p2]
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(3):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % 3]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        if len(xs) >= 2:
            hline(min(xs), max(xs), y, color, a)


# ---------------------------------------------------------------- palette
BG_TOP = hx("F8EAD6")
BG_BOT = hx("EBCFA9")
GLOW = hx("F5C98A")
HALO = hx("FFF3DF")
BODY_TOP = hx("FDF6EC")
BODY_BOT = hx("F2DFC4")
BROWN = hx("8A5A3B")
DARK = hx("5C3A26")
ORANGE = hx("E8963C")
TERRA = hx("C96F3F")
TERRA_DK = hx("A8542C")
COFFEE = hx("4A2E1E")
BLUSH = hx("E8927C")
STEAM = hx("FFF8EC")
SHADOW = hx("7A4A2E")
FLOOR = hx("EFC9A0")


def main():
    # ---- background: warm vertical gradient (morning light, top lighter)
    for y in range(H):
        t = y / (H - 1)
        c = lerp(BG_TOP, BG_BOT, t)
        i = y * W * 3
        for x in range(W):
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]
            i += 3

    # ---- single soft warm glow, top-left (the morning light source):
    # layered falloff, no hard ring edge
    soft_disc(-80, -120, 720, 520, GLOW, 0.22)
    soft_disc(-40, -60, 460, 330, GLOW, 0.12)

    # ---- soft halo behind the subject (lifts the focal point), layered
    soft_disc(512, 500, 430, 430, HALO, 0.30)

    # ---- floor rug + ground shadow (grounds the robot, nothing floats)
    fill_ellipse(512, 872, 330, 58, FLOOR, FLOOR, 0.45)
    fill_ellipse(512, 852, 255, 40, SHADOW, SHADOW, 0.16)

    # ---- soft offset shadow behind head + body (silhouette separation
    # from the pale background, without a harsh outline)
    fill_ellipse(526, 412, 196, 196, SHADOW, SHADOW, 0.07)
    fill_ellipse(524, 692, 112, 128, SHADOW, SHADOW, 0.06)

    # ---- feet
    fill_ellipse(452, 812, 56, 30, BODY_BOT, hx("E4C9A2"))
    fill_ellipse(572, 812, 56, 30, BODY_BOT, hx("E4C9A2"))

    # ---- body: small rounded torso
    fill_rrect(414, 556, 610, 806, 62, BODY_TOP, BODY_BOT)
    # belly patch, lighter and warmer
    fill_ellipse(512, 706, 68, 82, hx("FFF9EF"), hx("F7E8CF"), 0.55)

    # ---- arms reaching forward to the cup (thick beziers, body colour)
    stroke_bezier((436, 622), (418, 668), (452, 700), 44, BODY_TOP, 1.0)
    stroke_bezier((588, 622), (606, 668), (572, 700), 44, BODY_TOP, 1.0)

    # ---- ears: small warm discs
    fill_ellipse(330, 400, 34, 34, ORANGE, TERRA)
    fill_ellipse(694, 400, 34, 34, ORANGE, TERRA)

    # ---- head: big round head, the dominant shape
    fill_ellipse(512, 398, 186, 186, BODY_TOP, BODY_BOT)

    # ---- antenna: stem + one orange ball (the single accent)
    stroke_bezier((512, 222), (508, 192), (504, 168), 10, BROWN, 1.0)
    fill_ellipse(502, 150, 26, 26, ORANGE, TERRA)
    fill_ellipse(494, 142, 9, 9, hx("FFD9A0"), hx("FFD9A0"), 0.9)

    # ---- face: closed eyes (serene contentment), blush, small smile
    stroke_arc(432, 396, 30, 18, 162, 11, DARK)
    stroke_arc(592, 396, 30, 18, 162, 11, DARK)
    fill_ellipse(392, 468, 42, 25, BLUSH, BLUSH, 0.38)
    fill_ellipse(632, 468, 42, 25, BLUSH, BLUSH, 0.38)
    stroke_arc(512, 462, 22, 25, 155, 9, DARK)

    # ---- cup: terracotta, held in front of the chest
    fill_rrect(436, 606, 588, 762, 34, TERRA, TERRA_DK)
    # cream band around the cup
    fill_rrect(436, 668, 588, 700, 8, hx("F7E8CF"), hx("F7E8CF"))
    # coffee surface
    fill_ellipse(512, 610, 62, 16, COFFEE, COFFEE)
    fill_ellipse(498, 608, 26, 6, hx("7A5236"), hx("7A5236"), 0.8)
    # handle, right side
    stroke_arc(596, 684, 36, -72, 72, 14, TERRA_DK)

    # ---- hands: small paws overlapping the cup edges (holding it)
    fill_ellipse(446, 700, 30, 30, BODY_TOP, BODY_BOT)
    fill_ellipse(578, 700, 30, 30, BODY_TOP, BODY_BOT)

    # ---- tiny heart on the cup's cream band (a deliberate, clean detail;
    # the v1 heart floating on the face read as a smudge)
    hx0, hy0 = 512, 684
    fill_ellipse(hx0 - 8, hy0 - 3, 9, 9, TERRA_DK, TERRA_DK)
    fill_ellipse(hx0 + 8, hy0 - 3, 9, 9, TERRA_DK, TERRA_DK)
    fill_triangle((hx0 - 16, hy0 + 1), (hx0 + 16, hy0 + 1), (hx0, hy0 + 20),
                  TERRA_DK, 1.0)

    # ---- steam: short, faint wisps that fade before they cross the face
    for phase, amp, x0 in ((0.0, 10.0, 482), (2.1, 13.0, 512), (4.2, 10.0, 542)):
        for k in range(18):
            t = k / 17.0
            y = 598 - t * 118
            x = x0 + amp * math.sin(t * 4.4 + phase) * (0.3 + 0.7 * t)
            r = 6.0 + 5.0 * t
            fill_ellipse(x, y, r, r, STEAM, STEAM, 0.13 + 0.08 * (1.0 - t))

    # ---- write PNG (filter 0 rows, zlib level 9)
    os.makedirs("/output", exist_ok=True)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png += struct.pack(">I", 13) + b"IHDR" + ihdr
    png += struct.pack(">I", zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF)
    comp = zlib.compress(bytes(raw), 9)
    png += struct.pack(">I", len(comp)) + b"IDAT" + comp
    png += struct.pack(">I", zlib.crc32(b"IDAT" + comp) & 0xFFFFFFFF)
    png += struct.pack(">I", 0) + b"IEND"
    png += struct.pack(">I", zlib.crc32(b"IEND") & 0xFFFFFFFF)
    with open("/output/entry.png", "wb") as f:
        f.write(png)
    print("wrote /output/entry.png", len(png), "bytes")


if __name__ == "__main__":
    main()
