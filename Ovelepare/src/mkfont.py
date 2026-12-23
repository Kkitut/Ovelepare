"""Build all font files from outlines.json, with optical sidebearings and GPOS kerning.

fonts/static/otf     9 OpenType fonts with cubic (CFF) outlines
fonts/static/ttf     9 TrueType fonts
fonts/variable       1 variable TrueType font, wght 100-900
fonts/web            WOFF2 versions of the TrueType fonts, with ready CSS

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import argparse
import json
import os
import shutil
import unicodedata

import numpy as np
from fontTools import varLib
from fontTools.agl import UV2AGL
from fontTools.fontBuilder import FontBuilder
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

import interpolate

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.normpath(os.path.join(SRC_DIR, "..", "fonts"))
DEFAULT_IN = os.path.join(SRC_DIR, "outlines.json")

K = 700 / 160
B = 160
NM = {
    100: "Thin",
    200: "ExtraLight",
    300: "Light",
    400: "Regular",
    500: "Medium",
    600: "SemiBold",
    700: "Bold",
    800: "ExtraBold",
    900: "Black",
}
SW = {100: 4, 200: 6.5, 300: 9.5, 400: 13, 500: 16, 600: 19, 700: 22, 800: 25, 900: 28}
ABOVE, BELOW = 12, 7  # extra rows that only a family with accents uses
ROWS = np.arange(-14 - 4 * ABOVE, 198 + 4 * BELOW, 4.0)
CAP = 34
ZL = (ROWS >= 34) & (ROWS <= 158)
ZC = (ROWS >= 2) & (ROWS <= 158)


def gn(c):
    return UV2AGL.get(ord(c), f"uni{ord(c):04X}")


def base_of(c):
    """Base letter of an accented letter, else the character itself."""
    d = unicodedata.normalize("NFD", c)
    return d[0] if c.isalpha() else c


def ev(s, t):
    while len(s) > 1:
        s = [[a + (b - a) * t for a, b in zip(p, q)] for p, q in zip(s, s[1:])]
    return s[0]


def prof(C, tall=False):
    """Left/right ink edge per 4-unit band; without tall, ink beyond the plain rows counts in the last one."""
    lo, hi = (0, len(ROWS) - 1) if tall else (ABOVE, len(ROWS) - 1 - BELOW)
    L = np.full(len(ROWS), 1e3)
    R = np.full(len(ROWS), -1e3)
    for c in C:
        for s in c:
            n = 40
            P = np.array([ev(s, i / n) for i in range(n + 1)])
            i = np.clip(np.round((P[:, 1] + 14) / 4).astype(int) + ABOVE, lo, hi)
            np.minimum.at(L, i, P[:, 0])
            np.maximum.at(R, i, P[:, 0])
    return L, R


def layout(G, w):
    """Glyph order, character map, spacing and kerning of one weight.

    Kerning holds a value for each pair of base letters, and for a pair with accents only where it differs.
    """
    tgt = 43 - 0.4 * (w - 4)
    order = [".notdef", "space", "uni00A0"]
    cm = {32: "space", 0xA0: "uni00A0"}
    offset = {}  # moves a glyph from its drawing position to its left sidebearing
    adv = {"space": (round((84 - 0.4 * (w - 4)) * K), 0)}
    adv["uni00A0"] = adv["space"]
    Pf = {}
    tall = any(base_of(c) != c for c in G)

    adv[".notdef"] = (500, 50)

    for c, C in G.items():
        n = gn(c)
        order.append(n)
        cm[ord(c)] = n
        full = prof(C, tall)
        bc = base_of(c)
        L, R = prof(G[bc], tall) if bc != c else full  # an accent does not change its letter's spacing
        x0, x1 = L.min(), R.max()
        ink = L < 900
        lt = c.isalnum()
        Z = (ZL if c.islower() and c != "f" else ZC) if lt else ink
        dl = np.minimum(np.where(ink, L - x0, CAP), CAP)[Z].mean()
        dr = np.minimum(np.where(ink, x1 - R, CAP), CAP)[Z].mean()
        lo = 5 if lt else 8
        lsb, rsb = max(lo, tgt / 2 - 0.55 * dl + 3), max(lo, tgt / 2 - 0.55 * dr + 3)
        if c in ".,:;…":
            lsb, rsb = lsb * 0.8, rsb + 1
        if c in "-–—_+=<>*&%#@/\\−±×÷≠≈≤≥~^∞←→":
            lsb, rsb = lsb + 3, rsb + 3
        if bc != c:  # unless it would stick out of the glyph's own width
            lsb, rsb = max(lsb, x0 - full[0].min() + 4), max(rsb, full[1].max() - x1 + 4)
            L, R = full
            ink = L < 900
        Pf[n] = (np.where(ink, L - x0 + lsb, 1e3), np.where(ink, x1 - R + rsb, 1e3), c)
        offset[n] = lsb - x0
        adv[n] = (round((x1 - x0 + lsb + rsb) * K), 0)

    mind = 26 - 0.3 * w
    cl = "'\"’”‘“"
    kern, base_k = {}, {}
    family = {}  # base glyph -> itself and its accented forms, which share kerning
    for n in order[3:]:
        family.setdefault(gn(base_of(Pf[n][2])), []).append(n)
    for a in order[3:]:
        ra, ca = Pf[a][1], Pf[a][2]
        for b in order[3:]:
            lb, cb = Pf[b][0], Pf[b][2]
            if not (ca.isalnum() or cb.isalnum()):
                if not (ca in ".,…" and cb in cl):
                    continue
            la, lb_ = ca.isalnum(), cb.isalnum()
            Z = ZL if (ca.islower() or cb.islower()) else ZC
            if not (la and lb_):
                o = cb if la else ca
                if o not in ".,…:;-–—'\"’”‘“!?)(‚„¡¿‹›«»·":
                    continue
                Z = (Pf[b][0] < 900) if la else (ra < 900)
                Z = Z | np.roll(Z, 2) | np.roll(Z, -2)
            g = ra + lb
            near = min(np.min(np.hypot(np.maximum(0, ra + np.roll(lb, s)), 4 * abs(s))) for s in range(-4, 5))
            A = np.minimum(g, CAP * 1.9)[Z].mean()
            T_ = tgt + 9.5 if la and lb_ else tgt + 4
            k = np.clip((T_ - A) * 0.75, -20 if la and lb_ else -16, 5)
            md = mind + (6 if (ca in cl or cb in cl) else 0)
            pa, pb = gn(base_of(ca)), gn(base_of(cb))
            accented = (pa, pb) != (a, b)
            if accented:  # starts from the pair of base letters
                k = base_k.get((pa, pb), 0) / K
            if near + k < md:
                k = min(max(k, md - near), 18)
            v = round(k * K)
            if abs(v) < 8:
                v = 0
            if accented:
                if v != base_k.get((pa, pb), 0):
                    kern[a, b] = v
            elif v:
                base_k[a, b] = kern[a, b] = v
    return dict(order=order, cmap=cm, offset=offset, advance={n: a for n, (a, _) in adv.items()}, kern=kern, family=family)


def place(p, dx):
    """Outline units (y down) to font units."""
    return (p[0] + dx) * K, (B - p[1]) * K


def area(contour):
    P = [ev(s, i / 8) for s in contour for i in range(8)]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))


def notdef(pen):
    for x0, y0, x1, y1 in ((50, 0, 450, 700), (420, 30, 80, 670)):  # the inner box runs the other way round
        pen.moveTo((x0, y0))
        for p in ((x0, y1), (x1, y1), (x1, y0)):
            pen.lineTo(p)
        pen.closePath()


def draw(contours, dx, pen, as_cubic=False):
    """Draw one glyph; quadratic pieces become cubic on request."""
    t = lambda p: place(p, dx)
    for c in contours:
        pen.moveTo(t(c[0][0]))
        for i, s in enumerate(c):
            if len(s) == 2:
                if i < len(c) - 1:
                    pen.lineTo(t(s[1]))
            elif len(s) == 3 and as_cubic:
                a, q, b = map(t, s)
                pen.curveTo(*(tuple(u + (v - u) * 2 / 3 for u, v in zip(e, q)) for e in (a, b)), b)
            elif len(s) == 3:
                pen.qCurveTo(t(s[1]), t(s[2]))
            else:
                pen.curveTo(t(s[1]), t(s[2]), t(s[3]))
        pen.closePath()


def truetype_glyphs(G, info):
    glyphs = {"space": Glyph(), "uni00A0": Glyph()}
    pen = TTGlyphPen(None)
    notdef(pen)
    glyphs[".notdef"] = pen.glyph()
    for c, C in G.items():
        pen = TTGlyphPen(None)
        clockwise = area(max(C, key=lambda c_: abs(area(c_)))) <= 0
        draw(C, info["offset"][gn(c)], Cu2QuPen(pen, 0.6, reverse_direction=clockwise))
        glyphs[gn(c)] = pen.glyph()
    return glyphs


def cff_glyphs(G, info):
    charstrings = {}
    for n in info["order"]:
        pen = T2CharStringPen(info["advance"][n], None)
        if n == ".notdef":
            notdef(ReverseContourPen(pen))
        charstrings[n] = pen
    for c, C in G.items():
        if area(max(C, key=lambda c_: abs(area(c_)))) > 0:  # PostScript outlines run counter-clockwise
            C = [[s[::-1] for s in c_[::-1]] for c_ in C]
        draw(C, info["offset"][gn(c)], charstrings[gn(c)], as_cubic=True)
    return {n: pen.getCharString() for n, pen in charstrings.items()}


def compatible_glyphs(masters, infos):
    """TrueType glyphs of all weights on shared points, for the variable font."""
    out = [truetype_glyphs({}, info) for info in infos]
    for c in masters[0]:
        shapes, flags = interpolate.match([G[c] for G in masters])
        ends = np.cumsum([len(f) for f in flags]) - 1
        for glyphs, contours, info in zip(out, shapes, infos):
            g = Glyph()
            g.numberOfContours = len(contours)
            g.coordinates = GlyphCoordinates([place(p, info["offset"][gn(c)]) for points in contours for p in points])
            g.coordinates.toInt()
            g.flags = bytearray(f for points in flags for f in points)
            g.endPtsOfContours = [int(e) for e in ends]
            g.program = Program()
            g.program.fromBytecode(b"")
            glyphs[gn(c)] = g
    return out


def kern_feature(pairs, family, value):
    """Feature code: pairs of single glyphs first, then pairs of letter families that share a value."""
    rows, class_rows = [], []
    for a, b in pairs:
        if a in family and b in family and (len(family[a]) > 1 or len(family[b]) > 1):
            class_rows.append(f"  pos [{' '.join(family[a])}] [{' '.join(family[b])}] {value(a, b)};")
        else:
            rows.append(f"  pos {a} {b} {value(a, b)};")
    return "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n" + "\n".join(rows + class_rows) + "\n} kern;"


def assemble(family_name, wt, info, glyphs, truetype=True, kerning=True):
    """A complete font of one weight."""
    w = SW[wt]
    order, cm = info["order"], info["cmap"]
    st = NM[wt]
    rib = st in ("Regular", "Bold")
    ps = f"{family_name}-{st}"
    fb = FontBuilder(1000, isTTF=truetype)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cm)
    if truetype:
        fb.setupGlyf(glyphs)
        gt = fb.font["glyf"]
        lsb = {n: gt[n].xMin if gt[n].numberOfContours else 0 for n in order}
    else:
        notice = "Copyright (c) 2026 Kkitut"
        fb.setupCFF(ps, {"version": "1.000", "Notice": notice, "FullName": f"{family_name} {st}", "FamilyName": family_name, "Weight": st}, glyphs, {})
        boxes = {n: glyphs[n].calcBounds(None) for n in order}
        lsb = {n: round(b[0]) if b else 0 for n, b in boxes.items()}
    fb.setupHorizontalMetrics({n: (info["advance"][n], lsb[n]) for n in order})
    fb.setupHorizontalHeader(ascent=900, descent=-250, lineGap=0)

    names = dict(
        copyright="Copyright (c) 2026 Kkitut",
        familyName=family_name if rib else f"{family_name} {st}",
        styleName=st if rib else "Regular",
        uniqueFontIdentifier=f"1.000;KKIT;{ps}",
        fullName=f"{family_name} {st}",
        version="Version 1.000",
        psName=ps,
        manufacturer="Kkitut",
        designer="Kkitut",
        licenseDescription="SIL Open Font License, Version 1.1",
        licenseInfoURL="https://openfontlicense.org",
        typographicFamily=family_name,
        typographicSubfamily=st,
    )
    fb.setupNameTable(names)
    fb.setupOS2(
        version=4,
        usWeightClass=wt,
        usWidthClass=5,
        sTypoAscender=900,
        sTypoDescender=-250,
        sTypoLineGap=0,
        usWinAscent=900,
        usWinDescent=250,
        sCapHeight=700,
        sxHeight=560,
        fsSelection=(1 << 7) | (32 if st == "Bold" else 64),
        fsType=0,
        achVendID="KKIT",
        usDefaultChar=0,
        usBreakChar=32,
        ulUnicodeRange1=1,
        ulCodePageRange1=1,
        xAvgCharWidth=round(np.mean([a for a in info["advance"].values() if a])),
        usFirstCharIndex=32,
        usLastCharIndex=max(cm),
    )
    fb.setupPost(underlinePosition=-120, underlineThickness=round(w * K))
    fb.font["head"].macStyle = 1 if st == "Bold" else 0
    fb.font["head"].fontRevision = 1.0
    if kerning:
        fb.addOpenTypeFeatures(kern_feature(info["kern"], info["family"], lambda a, b: info["kern"][a, b]))
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.font["OS/2"].recalcCodePageRanges(fb.font)
    return fb.font


def variable_font(family_name, masters, infos, weights):
    """One font with a wght axis; every static weight is a master, so the named weights match the static fonts."""
    name = f"{family_name} Variable"
    ps = f"{family_name}Variable"
    doc = DesignSpaceDocument()
    doc.addAxis(AxisDescriptor(tag="wght", name="Weight", minimum=weights[0], default=400, maximum=weights[-1]))
    for wt, info, glyphs in zip(weights, infos, compatible_glyphs(masters, infos)):
        font = assemble(family_name, wt, info, glyphs, kerning=False)
        doc.addSource(SourceDescriptor(font=font, name=NM[wt], familyName=name, styleName=NM[wt], location={"Weight": wt}))
        doc.addInstance(InstanceDescriptor(familyName=name, styleName=NM[wt], postScriptFontName=f"{ps}-{NM[wt]}", location={"Weight": wt}))
    vf = varLib.build(doc, exclude=["STAT"])[0]

    # Kerning goes in as variable values, interpolated between the kerning of the static weights.
    base = infos[0]["family"]
    get = []
    for info in infos:
        parent = {n: b for b, members in info["family"].items() for n in members}
        get.append(lambda a, b, k=info["kern"], p=parent: k[a, b] if (a, b) in k else k.get((p[a], p[b]), 0))
    pairs = sorted({pair for info in infos for pair in info["kern"]})

    def value(a, b):
        v = [g(a, b) for g in get]
        return str(v[0]) if len(set(v)) == 1 else "(" + " ".join(f"wght={wt}:{x}" for wt, x in zip(weights, v)) + ")"

    addOpenTypeFeaturesFromString(vf, kern_feature(pairs, base, value))
    buildStatTable(
        vf,
        [dict(tag="wght", name="Weight", values=[dict(value=wt, name=NM[wt], **({"flags": 2, "linkedValue": 700} if wt == 400 else {})) for wt in weights])],
        elidedFallbackName="Regular",
    )
    table = vf["name"]
    for name_id, text in ((1, name), (2, "Regular"), (3, f"1.000;KKIT;{ps}"), (4, name), (6, ps), (16, name), (17, "Regular"), (25, ps)):
        table.setName(text, name_id, 3, 1, 0x409)
    table.names = [n for n in table.names if n.platformID == 3]
    return vf


def write_web(family_name, out_dir):
    """WOFF2 copies of the static and variable TrueType fonts, and a stylesheet for each set."""
    slug = family_name.lower()
    face = lambda family, weight, url: (
        f"@font-face {{\n  font-family: '{family}';\n  font-style: normal;\n  font-weight: {weight};\n"
        f"  font-display: swap;\n  src: url('./woff2/{url}') format('woff2');\n}}\n"
    )

    def convert(source, target):
        font = TTFont(source)
        font.flavor = "woff2"
        font.save(target)

    static, variable = (os.path.join(out_dir, "web", kind) for kind in ("static", "variable"))
    for folder in (static, variable):
        os.makedirs(os.path.join(folder, "woff2"))
    faces = []
    for wt, st in NM.items():
        name = f"{family_name}-{wt}-{st}"
        convert(os.path.join(out_dir, "static", "ttf", name + ".ttf"), os.path.join(static, "woff2", name + ".woff2"))
        faces.append(face(family_name, wt, name + ".woff2"))
    name = f"{family_name}Variable"
    convert(os.path.join(out_dir, "variable", name + ".ttf"), os.path.join(variable, "woff2", name + ".woff2"))
    with open(os.path.join(static, slug + ".css"), "w", encoding="utf-8") as f:
        f.write("\n".join(faces))
    with open(os.path.join(variable, slug + "-variable.css"), "w", encoding="utf-8") as f:
        f.write(face(f"{family_name} Variable", "100 900", name + ".woff2"))


def build_fonts(family_name="Ovelepare", outlines_path=DEFAULT_IN, out_dir=DEFAULT_OUT):
    with open(outlines_path, encoding="utf-8") as f:
        masters = {int(wt): G for wt, G in json.load(f).items()}
    for folder in ("static", "variable", "web"):  # leave anything else in the folder alone
        shutil.rmtree(os.path.join(out_dir, folder), ignore_errors=True)
    for folder in ("static/otf", "static/ttf", "variable"):
        os.makedirs(os.path.join(out_dir, folder))
    infos = {}
    for wt, G in masters.items():
        info = infos[wt] = layout(G, SW[wt])
        name = f"{family_name}-{wt}-{NM[wt]}"
        assemble(family_name, wt, info, truetype_glyphs(G, info)).save(os.path.join(out_dir, "static", "ttf", name + ".ttf"))
        assemble(family_name, wt, info, cff_glyphs(G, info), truetype=False).save(os.path.join(out_dir, "static", "otf", name + ".otf"))
        print(name, "ttf + otf, glyphs", len(info["order"]), "kern pairs", len(info["kern"]))
    path = os.path.join(out_dir, "variable", f"{family_name}Variable.ttf")
    variable_font(family_name, list(masters.values()), list(infos.values()), list(masters)).save(path)
    print(os.path.basename(path), os.path.getsize(path), "bytes")
    write_web(family_name, out_dir)
    print("web fonts written")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="Ovelepare")
    ap.add_argument("--in", dest="in_path", default=DEFAULT_IN)
    ap.add_argument("--out", dest="out_dir", default=DEFAULT_OUT)
    args = ap.parse_args()
    build_fonts(args.family, args.in_path, args.out_dir)
