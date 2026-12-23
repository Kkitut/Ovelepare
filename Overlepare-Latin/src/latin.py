"""Overlepare-Latin A–Z / a–z as parametric skeletons for any stem width w.

Same units as Ovelepare: cap height 0..160, x-height top 32, baseline 160, descender 194 (y down).
Every letter is drawn with one stroke weight and flat cuts. Capitals are round: straight strokes and true circular arcs.
The lowercase is angular and open, like its Ovelepare counterpart: 0, 45 and 90 degree strokes only.
Doubled strokes run parallel; crescents are the Ovelepare moon, the same circle shifted sideways.
Outer dimensions stay fixed while the weight grows inward.

latin(w) -> {char: [(name, path, clip, stroke width)]}; stroke width 0 = filled shape.
Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import math

from glyphs import arc, line, ring
from more_symbols import companion, gap, latin_n, latin_s

S2 = math.sqrt(2)
CAP, XH, BASE, DESC = 0, 32, 160, 194
T_TOP = 14  # the t stands between cap height and x-height
LETTERS = [chr(c) for c in (*range(65, 91), *range(97, 123))]


def turn(*pts):
    """Polyline whose 45 degree corner cuts between a horizontal and a vertical become true quarter circles."""
    d = line(pts[0])
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        if abs(abs(x1 - x0) - abs(y1 - y0)) > 1e-6:
            d += f" L{x1:.5f} {y1:.5f}"
            continue
        before = pts[i - 2] if i > 1 else None
        flat = abs(before[1] - y0) < 1e-6 if before else abs(pts[i + 1][0] - x1) < 1e-6
        cx, cy = (x0, y1) if flat else (x1, y0)
        a0 = math.degrees(math.atan2(y0 - cy, x0 - cx))
        a1 = math.degrees(math.atan2(y1 - cy, x1 - cx))
        d += arc(cx, cy, abs(x1 - x0), abs(x1 - x0), a0, a0 + (a1 - a0 + 180) % 360 - 180, False)
    return d


class Pen:
    """Part builders."""

    def __init__(self, w):
        self.w, self.h, self.n, self.d = w, w / 2, companion(w), gap(w)

    def main(self, name, path, clip=None):
        return (name, path, clip, self.w)

    def inner(self, name, path, clip=None):
        return ("Companion " + name, path, clip, self.n)

    def moon(self, cx, cy, r, d):
        """The ring's own circle shifted right by d, drawn between the points where it crosses the ring."""
        a = math.degrees(math.acos(-d / 2 / r))
        return self.inner("crescent", arc(cx + d, cy, r, r, a, 360 - a))

    def vee(self, W, top):
        """Pointed letter with a doubled left arm."""
        w, h, d = self.w, self.h, self.d
        m, v = W / 2, BASE - 0.5 * h
        k = 0.5
        for _ in range(40):  # run per unit of height that makes the arms end at the full width
            k = (m - h * math.hypot(1, k)) / (v - top)
        x = m + d * math.hypot(1, k)
        up = v - top + 60
        t = k * (v - top)
        return [
            self.main("Left arm", line((m - k * up, top - 60), (m + 60 * k, v + 60)), f"M-9 {top} L{m + t} {top} L{m} {v} L{m} {BASE} L-9 {BASE} Z"),
            self.main("Right arm", line((m + k * up, top - 60), (m - 100 * k, v + 100)), (m, top, W + 9, BASE)),
            self.inner("arm", line((x - k * up, top - 60), (x + 60 * k, v + 60)), f"M{m - t} {top} L{m + t} {top} L{m} {v} Z"),
        ]

    def zigzag(self, W, top):
        """W with a doubled first stroke."""
        H = BASE - top
        k = 0.3
        for _ in range(40):
            k = (W - self.w * math.hypot(1, k)) / 4 / H
        s, q = math.hypot(1, k), k * H
        x, o = self.h * s, 60 * k
        return [
            self.main("Zigzag", line((x - o, top - 60), (x + q, BASE), (x + 2 * q, top), (x + 3 * q, BASE), (x + 4 * q + o, top - 60)), (0, top, W, BASE)),
            self.inner("arm", line((x + self.d * s - o, top - 60), (x + self.d * s + q + o, BASE + 60)), f"M{x} {top} L{x + 2 * q} {top} L{x + q} {BASE} Z"),
        ]


def fit(W, height, t):
    """Run of a diagonal band of thickness t that exactly fills a W x height box."""
    L = W
    for _ in range(60):
        L = W - t * math.hypot(1, L / height)
    return L


def capitals(w):
    p = Pen(w)
    h, n, d, main, inner = p.h, p.n, p.d, p.main, p.inner
    b = BASE - h
    cb = BASE - n / 2  # companion line on the baseline
    R = 80 - h
    x2 = h + d
    dm = 40 * (160 - w) / 138  # crescent shift of the Ovelepare E
    stem = lambda x, y0=CAP, y1=BASE, name="Stem": main(name, line((x, y0), (x, y1)))
    bar = lambda x0, x1, y, name="Bar": main(name, line((x0, y), (x1, y)))
    wall = lambda x, y0, y1: inner("wall", line((x, y0), (x, y1)))
    box = lambda x1, y1=BASE, x0=0, y0=CAP: (x0, y0, x1, y1)
    D = {}

    # A: the Ovelepare A lifted onto two legs, so its base line becomes the crossbar.
    X = 158 - h
    r = X - h
    D["A"] = [
        main("Quarter arc + stem", line((h, BASE), (h, h + r)) + arc(X, h + r, r, r, 180, 270, False) + f" L{X} {BASE}"),
        inner("arc", arc(X, h + r, r - dm, r - dm, 180, 270), box(400, 112)),
        main("Bar", line((X - math.sqrt(r**2 - (h + r - 112) ** 2), 112), (X, 112))),  # starts on the arc
    ]

    X = 126 - h
    y = 88
    r = y - h
    q = b - y
    D["B"] = [
        stem(h),
        main("Upper bowl", line((h, h), (X, h)) + arc(X - r, h, r, r, 0, 90, False) + f" L{h} {y}"),
        main("Lower bowl", line((h, y), (X - q, y)) + arc(X - q, b, q, q, 270, 360, False) + f" L{h} {b}"),
    ]

    D["C"] = [main("Open ring", arc(80, 80, R, R, 45, 315)), p.moon(80, 80, R, dm)]
    D["D"] = [main("Bow", line((76, h), (h, h), (h, b), (76, b)) + arc(76, 80, R, R, 90, -90, False) + " Z"), wall(x2, h, b)]
    D["E"] = [main("Frame", line((118, h), (h, h), (h, b), (118, b))), inner("stem + bar", line((x2, b), (x2, 76), (112, 76)))]
    D["F"] = [main("Frame", line((118, h), (h, h), (h, BASE))), inner("stem + bar", line((h, cb), (x2, cb), (x2, 78), (112, 78)))]
    D["G"] = [main("Open ring", arc(80, 80, R, R, 0, -270) + f" L96 {b} L96 80 L{h} 80")]

    X = 158 - h
    D["H"] = [
        stem(h), stem(X), bar(h, X, 80),
        inner("upper wall", line((h, n / 2), (x2, n / 2), (x2, 80))),
        inner("lower wall", line((X, cb), (X - d, cb), (X - d, 80))),
    ]

    x = 52 + d / 4
    D["I"] = [bar(0, 104, h, "Cap bar"), bar(0, 104, b, "Base bar"), stem(x, h, b), inner("branch", line((x, 90 - d), (x - d, 90), (x - d, b)))]

    X = 122 - h
    q = (X - h) / 2
    disc = line((X, 0), (X, b - q)) + arc(X - q, b - q, q, q, 0, 180, False) + f" L{h} 0 Z"
    D["J"] = [
        bar(X - d - n / 2 - 14, X + h, h, "Cap bar"),
        main("Hook", line((X, h), (X, b - q)) + arc(X - q, b - q, q, q, 0, 180, False) + f" L{h} 90"),
        inner("wall", line((X - d, h), (X - d, 92), (X - d - 100, 192)), disc),
    ]

    y, t = 108, 38  # the lower arm meets the stem at y; the leg leaves it t further out
    D["K"] = [
        stem(h),
        main("Arm", line((h, y), (h + 200, y - 200)), box(400)),
        inner("arm", line((h, y - d * S2), (h + 200, y - d * S2 - 200)), box(400)),
        main("Leg", line((h + t, y - t), (h + t + 200, y - t + 200)), box(400)),
    ]

    # L: two nested lines round one centre.
    r = d + 22
    D["L"] = [
        main("Stem + foot", turn((h, CAP), (h, b - r), (h + r, b), (128, b))),
        inner("line", turn((x2, CAP), (x2, b - r), (h + r, b - d), (128, b - d))),
    ]
    def arch(x0, x1, top):
        r = (x1 - x0) / 2
        return line((x0, BASE), (x0, top + r)) + arc(x0 + r, top + r, r, r, 180, 360, False) + f" L{x1} {BASE}"

    W = 220
    m, X = W / 2, W - h
    D["M"] = [
        main("Left arch", arch(h, m, h)),
        main("Right arch", arch(m, X, h)),
        inner("arch", arch(m, X - d, h + d)),
        inner("wall", line((h, cb), (x2, cb), (x2, 0)), arch(h, m, h) + " Z"),
        inner("foot", line((X, cb), (X - d, cb))),
    ]

    D["N"] = latin_n(w)
    D["O"] = [main("Ring", ring((80, 80), R)), p.moon(80, 80, R, dm)]
    r = (100 - w) / 2
    bowl = lambda right: main("Bowl", line((h, h), (right - h - r, h)) + arc(right - h - r, h + r, r, r, 270, 450, False) + f" L{h} {h + 2 * r}")
    D["P"] = [stem(h), wall(x2, h, BASE), inner("foot", line((h, cb), (x2, cb))), bowl(138)]
    D["Q"] = [main("Ring", ring((80, 80), R)), p.moon(80, 80, R, dm), main("Tail", line((98, 98), (260, 260)), box(400, 180))]

    y = h + 2 * r
    x = 1.4 * h + 8
    D["R"] = [stem(h), bowl(130)] + [
        part("leg", line((x + o - 60, y - 60), (x + o + 100, y + 100)), box(400, 160, 0, y)) for part, o in ((main, 0), (inner, d * S2))
    ]

    D["S"] = latin_s(w)

    # T: the Ovelepare T turned upright.
    s = (160 - w) / 138
    cut = 80 + s * (22.9 + 0.47 * max(0, 22 - w))  # tips are cut level, where both arcs have met
    D["T"] = [
        main("Outer arc", arc(80, 80, R, R, 150, 390), box(160, cut)),
        main("Inner arc", arc(80, 80 + 60 * s, R, R, 180, 360), box(160, cut)),
        stem(80, 80 + 60 * s - R),
    ]

    # U: cup with the crescent resting on its floor.
    X = 148 - h
    r = (X - h) / 2
    D["U"] = [
        main("Cup", line((h, CAP), (h, b - r)) + arc(h + r, b - r, r, r, 180, 0, False) + f" L{X} {CAP}"),
        inner("crescent", arc(h + r, b - r - dm, r, r, 180, 0)),
    ]

    # V: the point runs right down into a short base bar, so no stem shows above it.
    W = 168
    left, right, arm = p.vee(W, CAP)
    D["V"] = [left, right, arm, bar(W / 2 - 38, W / 2 + 38, b, "Base bar")]

    D["W"] = p.zigzag(236, CAP)

    W = 170
    fall, rise = fit(W, BASE, w), fit(W, BASE, d + n)
    o = d / 2 * math.hypot(1, rise / BASE)
    cross = lambda x, L: line((x - L, -80), (x + L, 240))
    D["X"] = [main("Falling stroke", cross(W / 2, fall), box(W))] + [inner("rising stroke", cross(W / 2 + q, -rise), box(W)) for q in (-o, o)]

    X = 148 - h
    r = (X - h) / 2
    yc = 104 - r
    D["Y"] = [
        main("Cup", line((h, CAP), (h, yc)) + arc(h + r, yc, r, r, 180, 0, False) + f" L{X} {CAP}"),
        inner("crescent", arc(h + r, yc - dm, r, r, 180, 0), box(400)),
        stem(h + r, 104),
    ]
    W = 146
    run = fit(W, BASE, d + n)
    s = math.hypot(1, run / BASE)
    D["Z"] = [bar(0, W, h, "Top bar"), bar(0, W, b, "Base bar")] + [
        inner("diagonal", line((x + run * 0.5, -80), (x - run * 1.5, 240)), box(W)) for x in (W - n / 2 * s - d * s, W - n / 2 * s)
    ]
    return D


def lowercase(w):
    """Angular and open, after the a-l sketch and the Ovelepare lowercase: 0, 45 and 90 degree strokes only."""
    p = Pen(w)
    h, n, d, main, inner = p.h, p.n, p.d, p.main, p.inner
    t, b = XH + h, BASE - h
    H = b - t
    o = d * S2  # a doubled 45 degree stroke, measured along x or y
    x2 = h + d
    cb = BASE - n / 2
    far = 400
    stem = lambda x, y0=XH, y1=BASE, name="Stem": main(name, line((x, y0), (x, y1)))
    bar = lambda x0, x1, y, name="Bar": main(name, line((x0, y), (x1, y)))
    box = lambda x1, y1=BASE, x0=0, y0=XH: (x0, y0, x1, y1)
    rising = lambda x, y, r=far: line((x - r, y + r), (x + r, y - r))  # 45 degrees through (x, y)
    falling = lambda x, y, r=far: line((x - r, y - r), (x + r, y + r))
    e = 0.5 * w + 2.6  # half the square dot, as in symbols.py
    lift = 11 + 0.12 * (22 - w)
    open_ = 0.8 * w  # moves a doubled diagonal off its corner so the small triangle stays open

    def dot(x):
        y1 = XH - lift
        return ("Dot", line((x - e, y1 - 2 * e), (x + e, y1 - 2 * e), (x + e, y1), (x - e, y1)) + " Z", None, 0)

    D = {}

    # a: bar, stem and base around a doubled rising diagonal.
    X = H + open_ + h * S2 + h * 0.4
    xd = X - open_  # diagonal meets the top bar here
    D["a"] = [
        main("Bar + stem + base", line((X - H - open_ + 14, t), (X, t), (X, b), (xd - H, b))),
        main("Diagonal", rising(xd, t), box(X, BASE, 0, t)),
        inner("diagonal", rising(xd + o, t), box(X, b, 0, t)),
    ]

    # b, p: the same flag shaped bowl on an ascender or a descender.
    X = h + H + h * (2 - S2)  # the diagonal's lower edge meets the stem at the baseline
    flag = main("Bowl", line((h, t), (X, t), (X - 200, t + 200)), box(X + h + 3, BASE, h))
    D["b"] = [stem(h, CAP), flag]
    D["p"] = [stem(h, XH, DESC), flag, inner("stem", line((x2, b - d), (x2, DESC)))]

    # c: 45 degree point on the left, open right. The companion follows the whole lower arm and stops
    # short of the end, so it reads as a doubled stroke; a plain inner bar would read as e or E.
    x, y = h * S2, t + H / 2
    turn_x = x + H / 2  # both arms turn level here
    D["c"] = [
        main("Point", line((124, t), (turn_x, t), (x, y), (turn_x, b), (124, b))),
        inner("lower arm", line((x + o / 2, y - o / 2), (turn_x + o - d, b - d), (110, b - d))),
    ]

    # d, q: the bowl mirrored, with a doubled falling diagonal.
    X = h + 3 + H + open_
    xd = X - open_ - H
    sail = [
        main("Bar + diagonal", line((X, t), (xd, t), (xd + 200, t + 200)), box(X, BASE, 0)),
        inner("diagonal", falling(xd + o, t), box(X, BASE, 0, t)),
    ]
    D["d"] = [stem(X, CAP), inner("stem", line((X - d, CAP), (X - d, t))), *sail]
    D["q"] = [main("Stem + tail", line((X, XH), (X, b), (X + 90, b + 90)), box(400, DESC)), *sail]

    # e: the Ovelepare e with a doubled upper stroke and a middle bar.
    vx, vy = h * S2, 80 - 0.1 * max(0, w - 10)
    xe = vx + b - vy
    xi, yi = vx + o / 2, vy + o / 2  # where the second stroke and the bar leave the lower diagonal
    D["e"] = [
        main("Zigzag", line((vx + 200, vy - 200), (vx, vy), (xe, b), (xe - h - 48, b)), box(xe + h + 3)),
        inner("stroke", line((xi, yi), (xi + 200, yi - 200)), box(400)),
        main("Bar", line((xi, yi), (122, yi))),
    ]

    # f: slanted stem, doubled above the crossbar.
    ym = 74
    x = 88 + h * S2  # stem at the crossbar
    D["f"] = [
        main("Stem", rising(x, ym), box(400, y0=0)),
        inner("slash + crossbar", line((x - o + 200, ym - 200), (x - o, ym), (x + 60, ym)), box(400, y0=0, x0=x - o - h - 3)),
        bar(x - o + ym - h, x + ym - h + 46, h, "Top bar"),
    ]

    # g: slanted bowl with a doubled right side that runs on into the hook.
    yg, yh = 112, DESC - h
    xl, xr = h + 3, 206
    D["g"] = [
        main("Bowl", line((xr, t), (xl + yg - t, t), (xl, yg), (xr - yg + t, yg)), box(400)),
        main("Stroke + hook", line((xr - 40, t), (xr, t), (xr - yh + t, yh), (8, yh)), box(xr + h + 3, DESC)),
        inner("slash", line((xr - o, t), (xr - o - yg + t, yg))),
    ]

    # h: one hollow band
    X = 134 - h
    D["h"] = [
        stem(h, CAP),
        inner("ascender", line((h, n / 2), (x2, n / 2), (x2, t))),
        main("Shoulder", line((x2 - n / 2, t), (X, t), (X, BASE))),
        inner("shoulder", line((h, t + d), (X - d, t + d), (X - d, cb), (X, cb))),
    ]

    x, y = h + 4, 130
    D["i"] = [
        main("Stem + leg", line((x, XH), (x, y), (x + 200, y + 200)), box(400)),
        inner("leg", line((x, y - o), (x + 200, y - o + 200)), box(400)),
        dot(x),
    ]

    # j: short serif and a plain stem under the dot; the foot turns through a 45 degree cut and is doubled.
    # Nothing slants at the top, where it would fork like y.
    X = 70 + 0.4 * h
    c = 26
    yh = DESC - h
    D["j"] = [
        main("Serif + stem + foot", line((X - h - 24, t), (X, t), (X, yh - c), (X - c, yh), (0, yh))),
        inner("foot", line((X, yh - c - o), (X - c - o + d, yh - d), (6, yh - d))),
        dot(X),
    ]

    # k: stem on a hollow foot that turns up into the arm; the leg is doubled.
    x = 12 + h
    xf = x + 26 + 0.4 * w  # foot turns into the arm
    y = 122
    xa = xf + b - y
    D["k"] = [
        stem(x, CAP),
        bar(0, 2 * x, h, "Serif"),
        main("Foot + arm", line((x, b), (xf, b), (xf + 200, b - 200)), box(400)),
        inner("foot", line((x, b - d), (xf + d, b - d))),
        main("Leg", line((xa, y), (xa + 200, y + 200)), box(400)),
        inner("leg", line((xa + o / 2, y - o / 2), (xa + o / 2 + 200, y - o / 2 + 200)), box(400)),
    ]

    # l: angled flag and the same doubled leg as i; a closed foot would read as b.
    x, y = 26 + h, 134
    D["l"] = [
        main("Flag + stem + leg", line((0, h), (x - 20, h), (x, h + 20), (x, y), (x + 200, y + 200)), box(400, y0=0)),
        inner("leg", line((x, y - o), (x + 200, y - o + 200)), box(400)),
    ]

    # n, m: 45 degree shoulder into a hollow leg.
    X = 128 - h
    c = 40
    ci = max(c - d * (2 - S2), 2)
    band = lambda x0, X: [
        main("Shoulder", line((x0, t), (X - c, t), (X, t + c), (X, BASE))),
        inner("shoulder", line((x0, t + d), (X - d - ci, t + d), (X - d, t + d + ci), (X - d, cb), (X, cb))),
    ]
    D["n"] = [stem(h), *band(h, X)]
    M = 214
    D["m"] = [stem(h), stem(M / 2), bar(h, M / 2, t), *band(M / 2, M - h)]

    # o, u: a 45 degree corner with a companion slash
    X = 130 - h
    c = 34
    D["o"] = [
        main("Outline", line((h + c, t), (X, t), (X, b - c), (X - c, b), (h, b), (h, t + c)) + " Z"),
        inner("slash", line((h, t + c + o), (h + c + o, t))),
    ]
    D["u"] = [
        main("Cup", line((h, XH), (h, b - c), (h + c, b), (X, b))),
        stem(X),
        inner("slash", line((h, b - c - o), (h + c + o, b))),
    ]

    D["r"] = [main("Stem + hook", line((h, BASE), (h, t), (90, t), (90 - 30, t + 30)), box(90 + h + 3))]

    # s: the two hooks of the capital S, turning on 45 degree points. Four bars have to share the x-height,
    # so above Bold the stroke grows slower to keep all three gaps open.
    W = 110
    sw = min(w, (BASE - XH - 3 * 11.5) / 4)
    g = min(12 + 0.35 * (28 - w), (BASE - XH - 4 * sw) / 3)  # between the two bridge bars
    y0, y1 = XH + sw / 2, (XH + BASE - sw - g) / 2
    r = (y1 - y0) / 2
    x = sw / 2 * S2
    hook = [(W - 6, y0), (x + r, y0), (x, y0 + r), (x + r, y1), (W, y1)]
    D["s"] = [
        ("Upper hook", line(*hook), None, sw),
        ("Lower hook", line(*((W - px, XH + BASE - py) for px, py in hook)), None, sw),
    ]

    # t: a roof folded back into a slanted tab on the left and open on the right, over a doubled stem.
    top = T_TOP + h
    r = w + 11.5 + 0.2 * (28 - w)  # depth of the tab
    q = r * S2  # its width, so both channels are equally wide
    x = h + 3 + r + q  # left stem
    xr = x + d
    c = d + 5  # the right stem lands just inside the foot's diagonal
    D["t"] = [
        main("Roof + tab", line((xr + 40, top + 24), (xr + 16, top), (x - q, top), (x - q - r, top + r), (x - r, top + r), (x, top)), box(400, y0=0)),
        main("Stem + foot", line((x, top), (x, b - c), (x + c, b), (xr + 48, b))),
        inner("stem", line((xr, top), (xr, b - c + d))),
    ]

    # v, w, y: upright arms on 45 degree points.
    W = 130
    m = W / 2
    v = BASE - h * S2
    s = v - m + h
    k = v - m - d * S2
    end = (v + m - k) / 2
    nested = inner("point", line((x2, XH), (x2, x2 + k), (end, end + k)))
    D["v"] = [main("Point", line((h, XH), (h, s), (m, v), (W - h, s), (W - h, XH))), nested]
    D["y"] = [main("Left arm", line((h, XH), (h, s), (m, v))), main("Right arm + tail", line((W - h, XH), (W - h, s), (m - 90, v + 90)), (-200, XH, 400, DESC)), nested]
    W = 200
    k = (W - w) / 4
    D["w"] = [main("Double point", line((h, XH), (h, v - k), (h + k, v), (h + 2 * k, v - k), (h + 3 * k, v), (h + 4 * k, v - k), (h + 4 * k, XH))), inner("stem", line((x2, XH), (x2, v - abs(k - d))))]
    m = 64 + h * S2
    D["x"] = [main("Falling stroke", falling(m, 96), box(400)), main("Rising stroke", rising(m, 96), box(400)), inner("leg", line((m + o / 2, 96 + o / 2), (m + o / 2 - 200, 96 + o / 2 + 200)), box(400))]

    X = H + h * S2 + h * 0.4
    X2 = X + h + 3
    D["z"] = [
        main("Bar + diagonal + base", line((6, t), (X, t), (X - H, b), (X2, b)), box(X2)),
        inner("slash", rising(X + o, t), box(X2, b, 0, t)),
    ]
    return D


def latin(w):
    return {**capitals(w), **lowercase(w)}
