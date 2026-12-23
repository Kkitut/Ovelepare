"""Accented and extra Latin letters: Latin-1 and Latin Extended-A, plus the Romanian comma letters.

accents(w) -> {char: parts}, in the format and units of latin.py. An accented letter is its base letter plus a
mark. Marks use the font's own vocabulary: the square dot of i, the slash of the curly quotes and the square
comma with its 45 degree tail. Over and under capitals they are round (true circles), on lowercase angular.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import math
import unicodedata

import fam
from glyphs import arc, line, ring
from latin import BASE, CAP, DESC, S2, T_TOP, XH, latin
from more_symbols import companion, gap, shift, slash

ACCENTED = list(
    "ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿ"
    "ĀāĂăĄąĆćĈĉĊċČčĎďĒēĔĕĖėĘęĚěĜĝĞğĠġĢģĤĥĨĩĪīĬĭĮįİĴĵĶķĹĺĻļĽľŃńŅņŇňŌōŎŏŐőŔŕŖŗŘřŚśŜŝŞşŠšŢţŤťŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽžȘșȚț"
)
SPECIAL = list("ÆæÐðØøÞþßĐđĦħıĲĳĿŀŁłŊŋŒœŦŧ")
EXTRA_LETTERS = ACCENTED + SPECIAL

HEIGHT = 31  # height of a mark; with its clearance it just fits between cap height and the font's ascent
MARKS = {
    "\u0300": "grave", "\u0301": "acute", "\u0302": "circumflex", "\u0303": "tilde", "\u0304": "macron",
    "\u0306": "breve", "\u0307": "dot", "\u0308": "diaeresis", "\u030a": "ring", "\u030b": "double acute",
    "\u030c": "caron", "\u0326": "comma", "\u0327": "cedilla", "\u0328": "ogonek",
}
COMMA_BELOW = "ĢĶķĻļŅņŖŗ"  # encoded with a cedilla, always drawn with a comma
SLASH_CARON = "ďľťĽ"  # caron beside a tall stem becomes a slash

# Where marks sit, as a share of the base letter's width, when that is not the middle.
TOP_X = {"A": 0.66, "a": 0.6, "e": 0.6, "g": 0.66, "E": 0.52, "J": 0.68, "G": 0.5, "L": 0.2, "h": 0.22, "l": 0.36, "R": 0.46, "r": 0.5, "t": 0.6}
BOTTOM_X = {"c": 0.6, "t": 0.76, "k": 0.5, "R": 0.55, "r": 0.14, "l": 0.55, "L": 0.55, "T": 0.5, "K": 0.5}
OGONEK_X = {"a": 0.84, "E": 0.72, "e": 0.52, "I": 0.5, "U": 0.6, "u": 0.84}


def split_accent(c):
    """(base letter, mark name) of a precomposed letter."""
    base, mark = unicodedata.normalize("NFD", c)
    name = MARKS[mark]
    if c in COMMA_BELOW:
        name = "turned comma" if c == "ģ" else "comma"
    elif c == "ģ":
        name = "turned comma"
    elif c in SLASH_CARON:
        name = "slash"
    return base, name


def extent(parts, w):
    xs = [p[0] for c in fam.outline("", parts, w) for s in c for p in s]
    return min(xs), max(xs)


class Marks:
    """Mark builders. x is the centre; y is the edge of the mark that faces the letter."""

    def __init__(self, w, upper):
        self.w, self.upper = w, upper
        lighter = lambda limit, k: min(w, limit + max(0, w - limit) * k)  # small shapes gain weight more slowly
        self.slash_w = lighter(14, 0.45)
        self.fold_w = lighter(13, 0.2)
        self.ring_w = lighter(9.5, 0.12)
        self.r = 0.5 * lighter(22, 0.2) + 2.6  # half the square dot

    def square(self, x, y):
        r = self.r
        return ("Dot", line((x - r, y - 2 * r), (x + r, y - 2 * r), (x + r, y), (x - r, y)) + " Z", None, 0)

    def stroke(self, x, y, lean, height=HEIGHT):
        return slash(x, y, lean, height, self.slash_w)

    def acute(self, x, y):
        return [self.stroke(x + 3, y, 1)]

    def grave(self, x, y):
        return [self.stroke(x - 3, y, -1)]

    def double_acute(self, x, y):
        o = (self.slash_w + 11 + 0.3 * (28 - self.w)) * S2 / 2
        return [self.stroke(x + 3 - o, y, 1), self.stroke(x + 3 + o, y, 1)]

    def circumflex(self, x, y, turn=1):
        t = self.fold_w
        m = y - HEIGHT / 2
        tip = m - turn * (HEIGHT / 2 - t * S2 / 2)
        return [("Chevron", line((x - 90, tip + 90 * turn), (x, tip), (x + 90, tip + 90 * turn)), (x - 99, y - HEIGHT, x + 99, y), t)]

    def caron(self, x, y):
        return self.circumflex(x, y, -1)

    def tilde(self, x, y):
        t = self.fold_w
        if self.upper:
            r = 17
            q = r / S2
            m = y - 3 - t / 2 - (r - q)
            return [("Wave", arc(x - q, m + q, r, r, 225, 315) + arc(x + q, m - q, r, r, 135, 45, False), None, t)]
        a = 12  # rise, flat, fall, flat, rise
        f = 5 + 0.45 * t
        k = 1.5 * a + f
        lo, hi = y - 1 - t / 2, y - 1 - t / 2 - a
        return [("Zigzag", line((x - k, lo), (x - k + a, hi), (x - a / 2, hi), (x + a / 2, lo), (x + k - a, lo), (x + k, hi)), None, t)]

    def macron(self, x, y):
        t = self.fold_w
        return [("Bar", line((x - 30, y - 5 - t / 2), (x + 30, y - 5 - t / 2)), None, t)]

    def breve(self, x, y):
        t = self.fold_w
        if self.upper:
            r = 25
            return [("Bowl", arc(x, y - t / 2 - r, r, r, 180, 0), None, t)]
        s, f = 40, 9
        b = y - t / 2
        return [("Bowl", line((x - f - s, b - s), (x - f, b), (x + f, b), (x + f + s, b - s)), (x - 99, y - HEIGHT + 3, x + 99, y), t)]

    def dot(self, x, y):
        return [self.square(x, y)]

    def diaeresis(self, x, y):
        o = self.r + 6 + 0.12 * (28 - self.w)
        return [self.square(x - o, y), self.square(x + o, y)]

    def ring(self, x, y):
        t = self.ring_w
        y += 3
        r = (33.5 + 0.09 * self.w - t) / 2
        m = y - r - t / 2
        if self.upper:
            return [("Ring", ring((x, m), r), None, t)]
        k = r * math.tan(math.pi / 8)
        pts = [(k, -r), (r, -k), (r, k), (k, r), (-k, r), (-r, k), (-r, -k), (-k, -r)]
        return [("Octagon", line(*((x + a, m + b) for a, b in pts)) + " Z", None, t)]

    def slash(self, x, y):
        """Beside a stem: x is the stem's right edge, y its top."""
        return [self.stroke(x + 9 + HEIGHT / 2 + self.slash_w * S2 / 2, y + HEIGHT + 3, 1, HEIGHT + 3)]

    def comma(self, x, y, turn=1):
        r = min(self.r, 12.4)
        tw, L = 1.3 * r, 1.35 * r
        pts = [(-r, 0), (r, 0), (r, 2 * r), (r - L, 2 * r + L), (r - L - tw, 2 * r + L), (r - tw, 2 * r), (-r, 2 * r)]
        return [("Comma", line(*((x + a * turn, y + b * turn) for a, b in pts)) + " Z", None, 0)]

    def turned_comma(self, x, y):
        return self.comma(x, y, -1)

    def cedilla(self, x, y):
        """A short stem and the lower hook of s."""
        t = self.fold_w
        y0, y1 = y + 9 + t / 2, y + 53 - t / 2
        r = (y1 - y0) / 2
        if self.upper:
            hook = line((x, y - 2), (x, y0), (x + 6, y0)) + arc(x + 6, y0 + r, r, r, -90, 90, False) + f" L{x - 18} {y1}"
        else:
            hook = line((x, y - 2), (x, y0), (x + 8, y0), (x + 8 + r, y0 + r), (x + 8, y1), (x - 18, y1))
        return [("Hook", hook, None, t)]

    def ogonek(self, x, y):
        t = self.fold_w
        b = y + 50 - t / 2
        k = (b - y) / 2
        return [("Hook", line((x + 20, y - 20), (x - k, y + k), (x, b), (x + 16, b)), (x - 99, y - min(4, self.w / 2), x + 99, y + 60), t)]


def accents(w):
    letters = latin(w)
    lift = 11 + 0.12 * (22 - w)  # clearance between a letter and its mark, as under the dot of i
    D = {}
    size = {}

    def base_parts(k):
        return [p for p in letters[k] if p[0] != "Dot"]

    for c in ACCENTED:
        k, name = split_accent(c)
        parts = base_parts(k)
        if k not in size:
            size[k] = extent(parts, w)
        x0, x1 = size[k]
        at = lambda table: x0 + (x1 - x0) * table.get(k, 0.5)
        top = CAP if k.isupper() or k in "bdfhkl" else T_TOP if k == "t" else XH
        marks = Marks(w, c.isupper())
        draw = getattr(marks, name.replace(" ", "_"))
        if name == "slash":
            stem = {"l": 26 + w, "L": w / 2 + gap(w) + companion(w) / 2}.get(k, x1)
            mark = draw(stem, top)
        elif name == "ogonek":
            # on the right leg of A and i, otherwise on the bar that rests on the baseline
            legs = {"A": x1 - w / 2, "i": w / 2 + 34 + gap(w) * S2}
            mark = draw(legs.get(k, at(OGONEK_X)), BASE)
        elif name == "cedilla":
            mark = draw(at(BOTTOM_X), BASE)
        elif name == "comma":
            mark = draw(at(BOTTOM_X), BASE + 8)
        else:
            x = at(TOP_X)
            if k in "ij":  # exactly where the dot was
                dot = next(p for p in letters[k] if p[0] == "Dot")
                x = sum(extent([dot], w)) / 2
            mark = draw(x, top - lift)
        if k in "ij" and name == "ogonek":
            parts = letters[k]
        D[c] = parts + mark
    D.update(special(w, letters))
    return D


def special(w, letters):
    """Letters that are not a base letter plus a mark."""
    h, n, d = w / 2, companion(w), gap(w)
    main = lambda name, path, clip=None: (name, path, clip, w)
    inner = lambda name, path, clip=None: ("Companion " + name, path, clip, n)
    b, t = BASE - h, XH + h
    x2 = h + d
    s = min(w, 14 + max(0, w - 14) * 0.3)  # added cross strokes
    cross = lambda x0, x1, y: ("Cross stroke", line((x0, y), (x1, y)), None, s)
    slash = lambda x, y, x0, x1: ("Slash", line((x - 99, y + 99), (x + 99, y - 99)), (x0, -99, x1, 260), s)
    right = lambda k: extent(letters[k], w)[1]
    D = {}

    # Æ, Œ: the E's bars and companion on the right side of A and of a half O.
    X = 158 - h
    D["Æ"] = letters["A"] + [
        main("Top bar", line((X, h), (X + 98, h))),
        main("Base bar", line((X, b), (X + 98, b))),
        inner("bar", line((X, 76), (X + 90, 76))),
    ]
    R = 80 - h
    X = 80 + 40 * (160 - w) / 138  # centre of the O's crescent; its half circle closes on the stem here
    D["Œ"] = [
        main("Half ring + bars", line((X + 98, h), (80, h)) + arc(80, 80, R, R, 270, 90, False) + f" L{X + 98} {b}"),
        inner("half ring", line((X, h)) + arc(X, 80, R, R, 270, 90, False)),
        main("Stem", line((X, h), (X, b))),
        main("Bar", line((X, 80), (X + 90, 80))),
    ]
    for c, k in (("æ", "a"), ("œ", "o")):
        D[c] = letters[k] + shift(letters["e"], right(k) - 0.35 * w - 1)

    D["Ð"] = D["Đ"] = letters["D"] + [cross(-16, x2 + n / 2 + 20, 80)]
    x = right("d")
    D["đ"] = letters["d"] + [cross(x - d - w - 14, x + 13, 11)]
    D["Ħ"] = letters["H"] + [cross(-13, 171, 45)]
    D["ħ"] = [p for p in letters["h"] if "ascender" not in p[0]] + [  # open on top like d, or the bar would clog it
        inner("ascender", line((x2, CAP), (x2, t))),
        cross(-13, x2 + n / 2 + 13, 11),
    ]
    D["Ŧ"] = letters["T"] + [cross(80 - h - 26, 80 + h + 26, 120)]
    x0, x1 = extent([p for p in letters["t"] if "tem" in p[0]], w)
    D["ŧ"] = letters["t"] + [cross(x0 - 12, x0 + d + w / 2 + n / 2 + 14, 87)]

    D["Ł"] = letters["L"] + [slash(h + d / 2, 78, -15, x2 + n / 2 + 15)]
    x = 26 + h
    D["ł"] = letters["l"] + [slash(x, 80, x - h - 17, x + h + 17)]

    # Ø, ø: the slash replaces the companion and runs corner to corner.
    q = 80 / S2 + 11
    D["Ø"] = [letters["O"][0], main("Slash", line((-40, 200), (200, -40)), (80 - q - h / S2, 80 - q - h / S2, 80 + q + h / S2, 80 + q + h / S2))]
    X = 130 - h
    D["ø"] = [letters["o"][0], main("Slash", line((h - 99, b + 99), (X + 99, b - X + h - 99)), (-99, XH - 13, 400, BASE + 13))]

    # Þ, þ: the bowl of P halfway down a doubled stem; p with an ascender.
    r = (88 - w) / 2
    y = 80 - r
    D["Þ"] = [
        main("Stem", line((h, CAP), (h, BASE))),
        inner("stem", line((h, n / 2), (x2, n / 2), (x2, BASE - n / 2), (h, BASE - n / 2))),
        main("Bowl", line((h, y), (138 - h - r, y)) + arc(138 - h - r, 80, r, r, 270, 450, False) + f" L{h} {80 + r}"),
    ]
    D["þ"] = [main("Stem", line((h, CAP), (h, DESC)))] + letters["p"][1:]

    # ð: a cut-corner bowl whose right side leans back into a crossed ascender.
    y = 62 + h
    c = 28
    D["ð"] = [
        main("Bowl", line((h + c, y), (X, y), (X, b - c), (X - c, b), (h, b), (h, y + c)) + " Z"),
        main("Ascender", line((X, b - c), (X, y), (X - 200, y - 200)), (-99, CAP, 400, BASE)),
        slash(X - y + 22, 22, X - y + 7 - h / 2, X - y + 37 + h / 2),
    ]

    # ß: chamfered stem and two 45 degree points, like s.
    m = 68
    x, r, q = 66, (m - h) / 2, (b - m) / 2
    D["ß"] = [
        main("Stem + upper point", line((h, BASE), (h, h + 18), (h + 18, h), (x, h), (x + r, h + r), (x, m), (x - 14, m))),
        main("Lower point", line((x - 14, m), (x + 4, m), (x + 4 + q, m + q), (x + 4, b), (x - 18, b))),
    ]

    D["ı"] = [p for p in letters["i"] if p[0] != "Dot"]
    side = 17 + 0.3 * (28 - w)
    D["Ĳ"] = letters["I"] + shift(letters["J"], right("I") + side)
    D["ĳ"] = letters["i"] + shift(letters["j"], right("i") + side - extent(letters["j"], w)[0])
    dot = Marks(w, False)
    D["Ŀ"] = letters["L"] + dot.dot(x2 + n / 2 + 13 + dot.r, 80 + dot.r)
    D["ŀ"] = letters["l"] + dot.dot(26 + w + 13 + dot.r, 52 + dot.r)

    # Ŋ, ŋ: the right stem runs down into a hook.
    for c, k in (("Ŋ", "N"), ("ŋ", "n")):
        X = right(k) - h
        D[c] = letters[k] + [main("Hook", line((X, b - 9), (X, DESC - h), (X - h - 34, DESC - h)))]
    return D
