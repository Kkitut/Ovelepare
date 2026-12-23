"""More symbols for both families: the rest of ASCII, currency, typographic marks, maths, arrows and shapes.

more_symbols(w, shared) -> {char: parts}, in the format, units and rules of symbols.py, which merges them into sym(w).
The dollar and numero signs stand for Latin letters, so they contain a Latin S and N; Overlepare-Latin takes
its own S and N from here.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import math
import re

from glyphs import arc, line, ring

MORE = list("$€£¥¢^`~{}|¦¡¿«»‹›‚„·•′″°−±×÷≠≈≤≥∞§¶†‡©®™№‰←→↑↓◆◇★☆")
S2 = math.sqrt(2)
BASE = 160
AXIS = 90  # height of the maths signs, as in symbols.py


def companion(w):
    """Second strokes have the same weight; only above Bold do they grow a little slower."""
    return w if w <= 22 else 22 + 0.35 * (w - 22)


def gap(w):
    """Centreline distance between the two lines of a doubled stroke."""
    return (w + companion(w)) / 2 + 12 + 0.35 * (28 - w)


def slash(x, y, lean, height, t):
    """45 degree slash with flat cuts, centred on x and standing on y; lean 1 rises to the right."""
    m = y - height / 2
    return ("Slash", line((x - 60 * lean, m + 60), (x + 60 * lean, m - 60)), (x - 99, y - height, x + 99, y), t)


def shift(parts, dx, dy=0):
    """Move skeleton parts."""

    def path(d):
        n = iter(range(10**6))
        return re.sub(r"-?\d+(?:\.\d+)?", lambda m: f"{float(m[0]) + (dy if next(n) % 2 else dx):.5f}", d)

    clip = lambda c: path(c) if isinstance(c, str) else c and (c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy)
    return [(n, path(d), clip(c), t) for n, d, c, t in parts]


def latin_s(w):
    """S as two hooks, each a semicircle; their straight ends run side by side as the double bridge."""
    h = w / 2
    b, W = BASE - h, 122
    y1 = 80 - (w + 12 + 0.35 * (28 - w)) / 2
    y2 = BASE - y1
    r = (y1 - h) / 2
    return [
        ("Upper hook", line((W - 6, h), (h + r, h)) + arc(h + r, h + r, r, r, 270, 90, False) + f" L{W} {y1}", None, w),
        ("Lower hook", line((6, b), (W - h - r, b)) + arc(W - h - r, b - r, r, r, 90, -90, False) + f" L0 {y2}", None, w),
    ]


def latin_n(w):
    """N whose left stem rises into a round loop and leaves it, exactly at its 45 degree tangent, as the diagonal."""
    h = w / 2
    r = 19 + 0.22 * w
    c = h + r
    X = BASE - h - r * S2 + h * (2 - S2)  # the diagonal's lower edge meets the stem at the baseline
    loop = line((c + r, BASE), (c + r, c)) + arc(c, c, r, r, 0, -225, False) + f" L{c - r / S2 + 200} {c + r / S2 + 200}"
    return [("Stem + loop", loop, (0, 0, X + h, BASE), w), ("Stem", line((X, 0), (X, BASE)), None, w)]


def more_symbols(w, shared):
    """shared: the basic symbols, some of which are reused here."""
    h, r = w / 2, 0.5 * w + 2.6
    lighter = lambda limit, k: min(w, limit + max(0, w - limit) * k)  # dense signs gain weight more slowly
    dense = lighter(16, 0.35)
    thin = lighter(14, 0.45)  # single slashes
    dot = lambda x, y, r=r: ("Dot", line((x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)) + " Z", None, 0)
    bar = lambda x0, x1, y, t=w: ("Bar", line((x0, y), (x1, y)), None, t)
    stem = lambda x, y0, y1, t=w: ("Stem", line((x, y0), (x, y1)), None, t)
    D = {}

    # Currency
    D["$"] = latin_s(w) + [stem(61, -17, h), stem(61, BASE - h, BASE + 17)]
    R = 80 - h
    t = lighter(16, 0.5)
    k = (t + 11 + 0.3 * (28 - w)) / 2
    D["€"] = [("Open ring", arc(96, 80, R, R, 48, 312), None, w), bar(0, 100, 80 - k, t), bar(0, 100, 80 + k, t)]
    q = 36 - 0.2 * h
    x = 24 + h
    D["£"] = [
        ("Hook + stem", arc(x + q, h + q, q, q, -30, -180) + f" L{x} {BASE - h}", None, w),
        bar(0, 108, BASE - h),
        bar(0, 82, 86, t),
    ]
    m = 56 + h * S2
    k = t + 11 + 0.3 * (28 - w)
    y = 142 - t / 2 - k
    D["¥"] = [
        ("Arms", line((m - 99, 58 - 99), (m, 58), (m + 99, 58 - 99)), (0, 0, 2 * m, BASE), w),
        stem(m, 58, BASE), bar(m - 48, m + 48, y, t), bar(m - 48, m + 48, y + k, t),
    ]
    R = 64 - h
    D["¢"] = [("Open ring", arc(64, 96, R, R, 45, 315), None, w), stem(64, 15, 32 + h), stem(64, BASE - h, 177)]

    # ASCII
    t = lighter(16, 0.35)
    c = 44
    D["^"] = [("Chevron", line((c - 90, t / S2 + 90), (c, t / S2), (c + 90, t / S2 + 90)), (-99, 0, 199, 52), t)]
    D["`"] = [slash(20, 34, -1, 34, thin)]
    a = 24
    o = a / S2

    def wave(y, t=w):
        return ("Wave", arc(2 * o, y + o, a, a, 225, 315) + arc(4 * o, y - o, a, a, 135, 45, False), None, t)

    D["~"] = [wave(AXIS)]
    q, y0, y1 = 16, -12 + h, 172 - h
    x = q + h * S2
    D["{"] = [("Brace", line((x + 26, y0), (x, y0), (x, 80 - q), (x - q, 80), (x, 80 + q), (x, y1), (x + 26, y1)), None, w)]
    D["}"] = [("Brace", line((0, y0), (26, y0), (26, 80 - q), (26 + q, 80), (26, 80 + q), (26, y1), (0, y1)), None, w)]
    D["|"] = [stem(h, -12, 172)]
    D["¦"] = [stem(h, -12, 69), stem(h, 91, 172)]

    # Punctuation. Inverted marks hang from the x-height, as Spanish typography expects.
    e = 2 * r + 15 + 0.12 * (22 - w)
    D["¡"] = [dot(r, 32 + r), stem(r, 32 + e, 192)]
    turned = []
    for name, d, clip, t in shared["?"]:  # half turn of the shared question mark
        flat = [(200 - float(x), 192 - float(y)) for x, y in _points(d)]
        it = iter(flat)
        turned.append((name, "".join(p if p in "MLCZ" else "%.5f %.5f " % next(it) for p in _tokens(d)), None, t))
    D["¿"] = turned
    S = 36
    x = h * S2
    g = (w + 12 + 0.35 * (28 - w)) * S2
    leftward = lambda o: ("Chevron", line((x + S + o, 96 - S), (x + o, 96), (x + S + o, 96 + S)), None, w)
    rightward = lambda o: ("Chevron", line((o, 96 - S), (S + o, 96), (o, 96 + S)), None, w)
    D["‹"], D["«"] = [leftward(0)], [leftward(0), leftward(g)]
    D["›"], D["»"] = [rightward(0)], [rightward(0), rightward(g)]
    D["‚"], D["„"] = (shift(shared[k], 0, 140) for k in "’”")
    D["·"] = [dot(r, AXIS)]
    D["•"] = [dot(r + 9, AXIS, r + 9)]
    k = (thin + 11 + 0.35 * (28 - w)) * S2
    D["′"] = [slash(0, 36, 1, 36, thin)]
    D["″"] = [slash(0, 36, 1, 36, thin), slash(k, 36, 1, 36, thin)]
    s = lighter(13, 0.35)
    D["°"] = [("Ring", ring((30, 30), 30 - s / 2), None, s)]

    # Maths
    D["−"] = [bar(0, 100, AXIS)]
    D["±"] = [bar(0, 92, 74, dense), stem(46, 28, 120, dense), bar(0, 92, BASE - dense / 2, dense)]
    D["×"] = [("Falling stroke", line((0, AXIS - 38), (76, AXIS + 38)), None, w), ("Rising stroke", line((0, AXIS + 38), (76, AXIS - 38)), None, w)]
    k = h + r + 9 + 0.35 * (28 - w)
    D["÷"] = [bar(0, 100, AXIS), dot(50, AXIS - k), dot(50, AXIS + k)]
    D["≠"] = shared["="] + [("Slash", line((48 - 99, AXIS + 99), (48 + 99, AXIS - 99)), (-99, AXIS - 52, 199, AXIS + 52), dense)]
    k = (w + 12 + 0.35 * (28 - w)) / 2 + 3
    D["≈"] = [wave(AXIS - k, lighter(22, 0.5)), wave(AXIS + k, lighter(22, 0.5))]
    x, y, S = dense / S2, 66, 42
    D["≤"] = [("Chevron", line((x + S, y - S), (x, y), (x + S, y + S)), None, dense), bar(0, x + S + dense / 2, BASE - dense / 2, dense)]
    D["≥"] = [("Chevron", line((dense / 2, y - S), (dense / 2 + S, y), (dense / 2, y + S)), None, dense), bar(0, x + S + dense / 2, BASE - dense / 2, dense)]
    a = 30  # infinity: two circles joined by their 45 degree tangents
    c1, k = a + h, a * 2 * S2
    D["∞"] = [("Ribbon", arc(c1, AXIS, a, a, 45, 315) + f" L{c1 + k - a / S2} {AXIS + a / S2}" + arc(c1 + k, AXIS, a, a, 135, -135, False) + " Z", None, w)]

    # Reference marks
    t = lighter(16, 0.3)
    a = (172 - t) / 6  # section sign: a ring between two open hooks, all on one radius
    x, y = a + t / 2, 80
    D["§"] = [
        ("Ring", ring((x, y), a), None, t),
        ("Upper hook", arc(x, y - 2 * a, a, a, -20, -270), None, t),
        ("Lower hook", arc(x, y + 2 * a, a, a, 160, -90), None, t),
    ]
    a = 48 - h  # pilcrow: the P mirrored, with its doubled stem
    x, k = 60, gap(w)
    D["¶"] = [
        ("Bowl", line((x, h), (h + a, h)) + arc(h + a, h + a, a, a, 270, 90, False) + f" L{x} {h + 2 * a}", None, w),
        stem(x, 0, BASE), stem(x + k, 0, BASE, companion(w)), bar(x, x + k + companion(w) / 2, h),
    ]
    D["†"] = [stem(44, 0, BASE), bar(0, 88, 46)]
    D["‡"] = [stem(44, 0, BASE), bar(0, 88, 46), bar(0, 88, BASE - 46)]
    t, s = lighter(13, 0.4), lighter(11, 0.3)
    disc = ("Ring", ring((80, 80), 80 - t / 2), None, t)
    D["©"] = [disc, ("Open ring", arc(80, 80, 32, 32, 45, 315), None, s)]
    a = 18
    x, y = 59, 46 + s / 2
    D["®"] = [
        disc,
        ("Stem + bowl", line((x, 116), (x, y), (x + 20, y)) + arc(x + 20, y + a, a, a, -90, 90, False) + f" L{x} {y + 2 * a}", None, s),
        ("Leg", line((x + 8, y + 2 * a), (x + 108, y + 2 * a + 100)), (0, 0, 160, 116), s),
    ]
    s = lighter(9.5, 0.2)
    x = 62 + s / 2
    D["™"] = [
        bar(0, 52, s / 2, s), stem(26, 0, 64, s),
        ("M", line((x, 64), (x, s * 0.5 * (1 + S2)), (x + 26, s * 0.5 * (1 + S2) + 26), (x + 52, s * 0.5 * (1 + S2)), (x + 52, 64)), None, s),
    ]
    s = lighter(13, 0.4)
    a = 25
    x = 158 + 16 + a + s / 2
    D["№"] = latin_n(w) + [("Ring", ring((x, 46 + a + s / 2), a), None, s), bar(x - a - s / 2, x + a + s / 2, BASE - s / 2, s)]
    upper, bar_, lower = shared["%"]
    D["‰"] = [upper, bar_, lower] + shift([lower], 2 * 25 + lower[3] + 12 + 0.2 * (28 - w))

    # Arrows
    A, L = 40, 124
    tip = L - h * S2
    D["→"] = [("Shaft", line((0, AXIS), (tip, AXIS)), None, w), ("Head", line((tip - A, AXIS - A), (tip, AXIS), (tip - A, AXIS + A)), None, w)]
    D["←"] = [("Shaft", line((L, AXIS), (L - tip, AXIS)), None, w), ("Head", line((L - tip + A, AXIS - A), (L - tip, AXIS), (L - tip + A, AXIS + A)), None, w)]
    c, y = A + h / S2, 18
    D["↑"] = [("Shaft", line((c, y + L), (c, y + L - tip)), None, w), ("Head", line((c - A, y + L - tip + A), (c, y + L - tip), (c + A, y + L - tip + A)), None, w)]
    D["↓"] = [("Shaft", line((c, y), (c, y + tip)), None, w), ("Head", line((c - A, y + tip - A), (c, y + tip), (c + A, y + tip - A)), None, w)]

    # Shapes. The star is the one free angle: built from 45 degree edges it reads as a gear.
    def diamond(R):
        return line((60, AXIS - R), (60 + R, AXIS), (60, AXIS + R), (60 - R, AXIS)) + " Z"

    def star(R):
        a = math.pi / 5
        radii = (R, R * math.cos(2 * a) / math.cos(a))
        return line(*((R0 + radii[i % 2] * math.sin(i * a), 88 - radii[i % 2] * math.cos(i * a)) for i in range(10))) + " Z"

    D["◆"] = [("Diamond", diamond(60), None, 0)]
    D["◇"] = [("Diamond", diamond(60 - h * S2), None, w)]
    R0, t = 78, lighter(11, 0.2)
    D["★"] = [("Star", star(R0), None, 0)]
    D["☆"] = [("Star", star(R0 - t / 2 / math.sin(math.pi / 10)), None, t)]
    return D


def _tokens(d):
    return re.findall(r"[MLCZ]|-?[\d.]+ -?[\d.]+", d)


def _points(d):
    return [p.split() for p in _tokens(d) if p not in "MLCZ"]
