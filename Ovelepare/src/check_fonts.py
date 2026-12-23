"""Checks of the built font files, shared by the check.py of both families.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import os
import re

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

from mkfont import NM

VENDOR = "Kkitut"
LICENSE_URL = "https://openfontlicense.org"


def expected_files(family):
    slug = family.lower()
    names = [f"{family}-{wt}-{st}" for wt, st in NM.items()]
    return {
        *(f"static/otf/{n}.otf" for n in names),
        *(f"static/ttf/{n}.ttf" for n in names),
        *(f"web/static/woff2/{n}.woff2" for n in names),
        f"web/static/{slug}.css",
        f"variable/{family}Variable.ttf",
        f"web/variable/woff2/{family}Variable.woff2",
        f"web/variable/{slug}-variable.css",
    }


def kerning(font):
    """(left, right) -> value, reading glyph pairs before classes as shapers do."""
    subtables = [s for lookup in font["GPOS"].table.LookupList.Lookup for s in lookup.SubTable]
    tables = []
    for s in subtables:
        s = getattr(s, "ExtSubTable", s)
        amount = lambda r: getattr(r.Value1, "XAdvance", 0) if r.Value1 else 0
        if s.Format == 1:
            tables.append({a: {r.SecondGlyph: amount(r) for r in p.PairValueRecord} for a, p in zip(s.Coverage.glyphs, s.PairSet)})
        else:
            rows = [[amount(r) for r in c.Class2Record] for c in s.Class1Record]
            tables.append((set(s.Coverage.glyphs), s.ClassDef1.classDefs, s.ClassDef2.classDefs, rows))

    def value(a, b):
        for t in tables:
            if isinstance(t, dict):
                if b in t.get(a, ()):
                    return t[a][b]
            elif a in t[0]:
                return t[3][t[1].get(a, 0)][t[2].get(b, 0)]
        return 0

    return value


def measure(font):
    """Glyph name -> (advance, bounds, area)."""
    glyphs, out = font.getGlyphSet(), {}
    for n in font.getGlyphOrder():
        bounds, area = BoundsPen(None), AreaPen(None)
        glyphs[n].draw(bounds)
        glyphs[n].draw(area)
        out[n] = font["hmtx"][n][0], bounds.bounds or (0, 0, 0, 0), abs(area.value)
    return out


def difference(a, b):
    """Largest difference in advance width or bounds between two fonts, in font units."""
    return max(max(abs(x - y) for x, y in zip((a[n][0], *a[n][1]), (b[n][0], *b[n][1]))) for n in a)


def check_common(name, font, family, chars, fail):
    """Coverage, names, metrics and kerning that every file must have."""
    cmap = font.getBestCmap()
    size = measure(font)
    missing = [c for c in chars if ord(c) not in cmap or not size[cmap[ord(c)]][2]]
    extra = [chr(c) for c in cmap if chr(c) not in chars and c not in (32, 0xA0)]
    if missing or extra or 32 not in cmap:
        fail(f"{name}: missing {missing}, unexpected {extra}")
    text = font["name"].getDebugName
    if text(16) != family or text(9) != VENDOR or text(14) != LICENSE_URL:
        fail(f"{name}: family name, designer or license is wrong")
    low, high = min(s[1][1] for s in size.values()), max(s[1][3] for s in size.values())
    if high > font["hhea"].ascent or low < font["hhea"].descent:
        fail(f"{name}: ink {low}..{high} is outside the vertical metrics")
    if not font["OS/2"].ulUnicodeRange1 & 1 or not font["OS/2"].ulCodePageRange1 & 1:
        fail(f"{name}: Unicode or code page ranges are not set")
    if "GPOS" not in font or "kern" not in {f.FeatureTag for f in font["GPOS"].table.FeatureList.FeatureRecord}:
        fail(f"{name}: no kerning")
        return size, None
    return size, kerning(font)


def check_variable(name, path, family, chars, static, fail):
    """Axis, instances, and that the named weights match the static fonts and the weights between them stay in between."""
    font = TTFont(path)
    lost = {"fvar", "gvar", "HVAR", "STAT", "glyf"} - set(font.keys())
    if lost:
        fail(f"{name}: no {sorted(lost)}")
        return
    check_common(name, font, f"{family} Variable", chars, fail)
    axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]
    if axes != [("wght", 100, 400, 900)]:
        fail(f"{name}: axes are {axes}")
    instances = {i.coordinates["wght"]: font["name"].getDebugName(i.subfamilyNameID) for i in font["fvar"].instances}
    if instances != NM:
        fail(f"{name}: named instances are {instances}")
    letters = [n for c, n in font.getBestCmap().items() if chr(c).isascii()]
    at = lambda wt: instancer.instantiateVariableFont(TTFont(path), {"wght": wt})
    for wt, (size, kern) in static.items():
        instance = at(wt)
        if difference(measure(instance), size) > 2:
            fail(f"{name} at {wt}: differs from the static font")
        value = kerning(instance)
        if kern and any(abs(value(a, b) - kern(a, b)) > 1 for a in letters for b in letters):
            fail(f"{name} at {wt}: kerning differs from the static font")
    for lo, hi in zip(list(static), list(static)[1:]):
        middle = measure(at((lo + hi) / 2))
        for n, (_, box, area) in middle.items():  # points that cross or jump change the ink area or the bounds
            a, b = static[lo][0][n], static[hi][0][n]
            off = max(max(min(p, q) - m, m - max(p, q)) for m, p, q in zip(box, a[1], b[1]))
            slack = 0.03 * max(a[2], b[2]) + 60
            if off > 3 or not min(a[2], b[2]) - slack <= area <= max(a[2], b[2]) + slack:
                fail(f"{name} at {(lo + hi) // 2}: {n} is distorted")


def check_css(name, path, faces, fail):
    with open(path, encoding="utf-8") as f:
        css = f.read()
    urls = re.findall(r"url\('([^']+)'\)", css)
    if css.count("@font-face") != faces or len(urls) != faces or not all(os.path.isfile(os.path.join(os.path.dirname(path), u)) for u in urls):
        fail(f"{name}: needs {faces} @font-face rules with existing files")


def check_fonts(family, fonts_dir, chars, fail):
    """Check every file under fonts/; chars is the exact character set apart from spaces."""
    chars = set(chars)
    found = {os.path.relpath(os.path.join(d, f), fonts_dir).replace(os.sep, "/") for d, _, files in os.walk(fonts_dir) for f in files}
    want = expected_files(family)
    if found != want:
        fail(f"fonts/: missing {sorted(want - found)}, unexpected {sorted(found - want)}")
        return
    file = lambda name: os.path.join(fonts_dir, name)
    static = {}
    for wt, st in NM.items():
        n = f"{family}-{wt}-{st}"
        paths = f"static/ttf/{n}.ttf", f"static/otf/{n}.otf", f"web/static/woff2/{n}.woff2"
        ttf, otf, web = fonts = [TTFont(file(p)) for p in paths]
        if "glyf" not in ttf or "CFF " not in otf or otf.sfntVersion != "OTTO" or web.flavor != "woff2":
            fail(f"{n}: a file has the wrong outline format")
            continue
        results = [check_common(p, f, family, chars, fail) for p, f in zip(paths, fonts)]
        if any(f["OS/2"].usWeightClass != wt for f in fonts):
            fail(f"{n}: weight class is wrong")
        if difference(results[0][0], results[1][0]) > 1.5 or difference(results[0][0], results[2][0]) > 0:
            fail(f"{n}: the formats do not match each other")
        static[wt] = results[0]
    if len(static) == len(NM):
        for name in (f"variable/{family}Variable.ttf", f"web/variable/woff2/{family}Variable.woff2"):
            check_variable(name, file(name), family, chars, static, fail)
    slug = family.lower()
    check_css(f"{slug}.css", file(f"web/static/{slug}.css"), len(NM), fail)
    check_css(f"{slug}-variable.css", file(f"web/variable/{slug}-variable.css"), 1, fail)
