"""Build Overlepare-Latin: fonts/, design.figcraft, README images and QA previews.

Letters come from latin.py, accented letters from accents.py. The outline engine, digits, symbols, font
writer, board and showcase renderer are imported from the sibling Ovelepare family, so both families always
share them.

    python build.py            # everything
    python build.py fonts      # or only: fonts | board | showcase

Images go to ../../assets/Overlepare-Latin (tracked) and ../../previews/Overlepare-Latin (ignored).

Needs skia-pathops, fonttools, brotli, numpy and pillow (see ../../requirements.txt), figcraft-cli and Chrome.
Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import json
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SRC_DIR)
REPO_DIR = os.path.dirname(BASE_DIR)
sys.path.append(os.path.join(REPO_DIR, "Ovelepare", "src"))

import fam
from accents import EXTRA_LETTERS, accents
from digits import digits
from latin import latin
from symbols import sym

FAMILY = "Overlepare-Latin"
ASSETS = os.path.join(REPO_DIR, "assets", FAMILY)
PREVIEWS = os.path.join(REPO_DIR, "previews", FAMILY)
HERO_CARDS = ["uppercase_04_700_bold.png", "uppercase_06_900_black.png"]


def glyph_outlines(w):
    """All glyphs at stem width w, as contours of line/curve segments."""
    return {k: fam.outline(k, parts, w) for k, parts in {**latin(w), **digits(w), **sym(w), **accents(w)}.items()}


def build_fonts():
    import mkfont

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "outlines.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({wt: glyph_outlines(w) for wt, w in fam.WT.items()}, f)
        mkfont.build_fonts(FAMILY, path, os.path.join(BASE_DIR, "fonts"))


def build_board():
    import build_figcraft

    letters = latin(22)

    def outline(k):
        C = fam.outline(k, letters[k], 22)
        xs, ys = zip(*(p for c in C for s in c for p in s))
        return fam.svg(C), [min(xs), min(ys), max(xs), max(ys)], len(C), None

    sections = [("Accented letters", EXTRA_LETTERS, accents(22))]
    build_figcraft.outline = outline  # the board draws our letters instead of the conscript
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(PREVIEWS, exist_ok=True)
    png = os.path.join(ASSETS, "design.png")
    build_figcraft.build_board(figcraft_path=os.path.join(BASE_DIR, "design.figcraft"), png_path=png, title=FAMILY, extra=sections)
    build_figcraft.crop_sections(png, PREVIEWS)


def build_showcase():
    import render_showcase
    import specimen

    cards = os.path.join(PREVIEWS, "showcase")
    render_showcase.render_all(FAMILY, BASE_DIR, cards)
    specimen.render(FAMILY, os.path.join(BASE_DIR, "fonts", "static", "ttf"), cards)
    os.makedirs(ASSETS, exist_ok=True)
    render_showcase.stack(cards, "section_", os.path.join(ASSETS, "weights_specimen.png"))
    render_showcase.stack(cards, "quote_", os.path.join(ASSETS, "quotes_showcase.png"))
    for name in HERO_CARDS:
        shutil.copyfile(os.path.join(cards, name), os.path.join(ASSETS, name))


STEPS = {"fonts": build_fonts, "board": build_board, "showcase": build_showcase}

if __name__ == "__main__":
    for step in sys.argv[1:] or STEPS:
        STEPS[step]()
