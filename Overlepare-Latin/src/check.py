"""Check the outlines and the built fonts of Overlepare-Latin; exits non-zero on any failure.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import glob
import math
import os
import re
import sys

sys.dont_write_bytecode = True
from build import BASE_DIR, FAMILY, glyph_outlines  # also sets up the path to the shared modules
import fam
import glyphs
from accents import ACCENTED, EXTRA_LETTERS, accents, split_accent
from check_fonts import check_fonts, kerning
from digits import DIGITS
from fontTools.ttLib import TTFont
from latin import LETTERS, T_TOP, latin
from more_symbols import MORE, companion, gap
from symbols import SYMBOLS, sym

COUNTERS = {**dict.fromkeys("CGIJNRTUYZbfhkmnpu", 1), **dict.fromkeys("ABDHMOQadgoqt", 2), "P": 3}  # closed counters every weight must keep
MIN_CHANNEL = 11  # narrowest allowed width of a counter or channel, in units (cap height 160)
FREE_ANGLES = "VWXZ"  # capitals whose diagonals are fitted to their width
STARS = "★☆"  # the only symbols off the 45 degree grid
SLANTED_ENDS = "CQT"  # capitals whose arcs end in cuts across the stroke
TOP = {**dict.fromkeys("bdfhkl", 0), "t": T_TOP, **dict.fromkeys("acegmnopqrsuvwxyz", 32)}
BOTTOM = {**dict.fromkeys("gjpqy", 194), "Q": 180}
ASCENT, DESCENT = 900, -250  # vertical metrics written by mkfont.py; no ink may pass them
MIN_MARK_GAP = 7  # clearance between a letter and a mark that does not touch it
TOUCHING = ("cedilla", "ogonek")


def off_angle(a, b):
    """Distance in degrees from the nearest multiple of 45."""
    t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 45
    return min(t, 45 - t)


def check_skeletons(w, fail):
    """Straight strokes run at clean angles; curves are arcs of true circles, in capitals only."""
    if gap(w) - (w + companion(w)) / 2 < MIN_CHANNEL:
        fail(f"w={w}: companion lines are too close")
    if w <= 22 and companion(w) != w:
        fail(f"w={w}: doubled strokes are not one weight")
    for k, parts in {**latin(w), **accents(w), **{k: sym(w)[k] for k in MORE}}.items():
        free = STARS if k in MORE else FREE_ANGLES
        base = split_accent(k)[0] if k in ACCENTED else k
        for name, d, _, _ in parts:
            cur = start = None
            for c, args in re.findall(r"([MLCZ])([^MLCZ]*)", d):
                v = [float(x) for x in args.split()]
                pts = list(zip(v[::2], v[1::2])) or [start]
                if c == "M":
                    start = pts[0]
                elif c == "C":
                    # On a true circle the end tangents are equally long and mirror about the chord.
                    p0, p1, p2, p3 = cur, *pts
                    if k.islower():
                        fail(f"w={w} {k} {name}: lowercase must be angular")
                    if abs(math.dist(p0, p1) - math.dist(p2, p3)) > 0.01 or abs(math.dist(p0, p2) - math.dist(p1, p3)) > 0.01:
                        fail(f"w={w} {k} {name}: curve is not circular")
                elif math.dist(cur, pts[0]) > 0.05 and base not in free and off_angle(cur, pts[0]) > 0.05:
                    fail(f"w={w} {k} {name}: stroke angle is off")
                if c in "LC" and math.dist(cur, pts[-1]) < 0.3:
                    fail(f"w={w} {k} {name}: segment has no length")
                cur = pts[-1]


def check_outlines(wt, G, fail):
    for k in LETTERS:
        pts = [p for c in G[k] for s in c for p in s]
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        if k not in "ij" and abs(y0 - TOP.get(k, 0)) > 3.5 or abs(y1 - BOTTOM.get(k, 160)) > 3.5:
            fail(f"{wt} {k}: height {y0:.1f}..{y1:.1f}")
        for c in G[k]:
            for s in c:
                if len(s) == 2 and math.dist(*s) > 3 and k not in FREE_ANGLES + SLANTED_ENDS and off_angle(*s) > 0.3:
                    fail(f"{wt} {k}: outline edge angle is off")
        solid = max(G[k], key=lambda c: abs(glyphs.area(c)))
        holes = [c for c in G[k] if glyphs.area(c) * glyphs.area(solid) < 0]
        if len(holes) != COUNTERS.get(k, 0):
            fail(f"{wt} {k}: {len(holes)} counters")
        for c in holes:
            q = [p for s in c for p in s]
            size = min(max(p[i] for p in q) - min(p[i] for p in q) for i in (0, 1))
            if size < MIN_CHANNEL:
                fail(f"{wt} {k}: counter only {size:.1f} wide")


def holes_of(C):
    solid = max(C, key=lambda c: abs(glyphs.area(c)))
    return [c for c in C if glyphs.area(c) * glyphs.area(solid) < 0]


def points(C):
    return [glyphs.ev(s, i / 12) for c in C for s in c for i in range(12 if len(s) > 2 else 13)]


def check_extras(outlines, fail):
    """Accents and the wider symbols: same structure in all weights, open counters, clear marks, nothing clipped."""
    structure = lambda C: (len(C) - len(holes_of(C)), len(holes_of(C)))
    for wt, G in outlines.items():
        for k in EXTRA_LETTERS + MORE:
            if structure(G[k]) != structure(outlines[700][k]):
                fail(f"{wt} {k}: structure {structure(G[k])} differs from Bold {structure(outlines[700][k])}")
            for c in holes_of(G[k]):
                x, y = zip(*(p for s in c for p in s))
                if min(max(x) - min(x), max(y) - min(y)) < MIN_CHANNEL:
                    fail(f"{wt} {k}: counter only {min(max(x) - min(x), max(y) - min(y)):.1f} wide")
            y = [p[1] for p in points(G[k])]
            if (160 - min(y)) * 4.375 > ASCENT or (160 - max(y)) * 4.375 < DESCENT:
                fail(f"{wt} {k}: ink from {min(y):.1f} to {max(y):.1f} leaves the line")
        for k in ACCENTED:
            base, mark = split_accent(k)
            C = G[k]
            bare = [c for c in G["ı" if base == "i" and mark != "ogonek" else base]]
            if base == "j":
                bare = bare[:1] if abs(glyphs.area(bare[0])) > abs(glyphs.area(bare[-1])) else bare[-1:]
            if mark in TOUCHING:
                if structure(C)[0] != structure(bare)[0]:
                    fail(f"{wt} {k}: {mark} is not attached")
                continue
            box = lambda c: [round(f(p[i] for p in points([c])), 1) for f in (min, max) for i in (0, 1)]
            own = [box(c) for c in bare]
            marks = [c for c in C if box(c) not in own]
            if len(marks) != len(C) - len(bare) or not marks:
                fail(f"{wt} {k}: {mark} runs into the letter")
                continue
            letter = points(bare)
            near = min(math.dist(p, q) for p in points(marks) for q in letter)
            if near < MIN_MARK_GAP:
                fail(f"{wt} {k}: {mark} only {near:.1f} from the letter")


def check_accent_spacing(name, font, cmap, fail):
    """Accented letters keep the kerning of their base letter, or a looser value where the mark needs room."""
    value = kerning(font)
    glyf, hmtx = font["glyf"], font["hmtx"]
    for k in ACCENTED:
        base = cmap[ord(split_accent(k)[0])]
        g = cmap[ord(k)]
        if hmtx[g][0] < hmtx[base][0] - 1:
            fail(f"{name} {k}: narrower than its base letter")
        if glyf[g].xMin < 0 or glyf[g].xMax > hmtx[g][0]:
            fail(f"{name} {k}: mark sticks out of the advance width")
        for other in "ATVaeot":
            o = cmap[ord(other)]
            if value(g, o) < value(base, o) or value(o, g) < value(o, base):
                fail(f"{name} {k}: kerning with {other} is tighter than for {split_accent(k)[0]}")


def main():
    problems = []
    fail = problems.append
    outlines = {wt: glyph_outlines(w) for wt, w in fam.WT.items()}
    for wt, w in fam.WT.items():
        check_skeletons(w, fail)
        check_outlines(wt, outlines[wt], fail)
    check_extras(outlines, fail)
    check_fonts(FAMILY, os.path.join(BASE_DIR, "fonts"), [*LETTERS, *DIGITS, *SYMBOLS, *EXTRA_LETTERS], fail)
    for path in sorted(glob.glob(os.path.join(BASE_DIR, "fonts", "static", "ttf", "*.ttf"))):
        font = TTFont(path)
        cmap = font.getBestCmap()
        if all(ord(c) in cmap for c in ACCENTED):
            check_accent_spacing(os.path.basename(path), font, cmap, fail)
    print("\n".join(problems) or f"OK: 9 otf, 9 ttf, 9 woff2, variable ttf + woff2, css; each {len(LETTERS)} letters, {len(DIGITS)} digits, {len(SYMBOLS)} symbols, {len(EXTRA_LETTERS)} accented and extra letters")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
