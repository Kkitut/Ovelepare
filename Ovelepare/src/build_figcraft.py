"""Build and render the FigCraft specimen board (Alphabet + Digits + Symbols).

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import tempfile

import fam
from digits import DIGITS, digits
from glyphs import outline
from symbols import MORE, ORDER

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FIGCRAFT = os.path.normpath(os.path.join(SRC_DIR, "..", "design.figcraft"))
DEFAULT_PREVIEW_PNG = os.path.normpath(os.path.join(SRC_DIR, "..", "..", "previews", "Ovelepare", "design.png"))
DEFAULT_ASSET_PNG = os.path.normpath(os.path.join(SRC_DIR, "..", "..", "assets", "Ovelepare", "design.png"))
DEFAULT_CLI = os.environ.get("FIGCRAFT_CLI") or shutil.which("figcraft-cli") or "figcraft-cli"

BG, PANEL, CARD, INK, BADGE = "#000000", "#0E0E0F", "#19191B", "#FFFFFF", "#C6C6C6"


def build_board(figcraft_path=DEFAULT_FIGCRAFT, png_path=DEFAULT_ASSET_PNG, title="Ovelepare", cli=DEFAULT_CLI, extra=()):
    """extra: more sections of small cards at the end, as (title, characters, {character: parts})."""
    extra = [("More symbols", MORE, fam.sym(22)), *extra]
    cmds = [
        {"command": "file.new", "params": {"name": title}},
        {"command": "page.rename", "params": {"name": "Alphabet"}},
        {"command": "page.setBackground", "params": {"color": BG}},
    ]
    n = 1

    def add(c, **p):
        nonlocal n
        cmds.append({"command": c, "params": p})
        n += 1
        return n

    def frame(name, x, y, w, h, parent=None, **pr):
        p = dict(x=x, y=y, width=w, height=h, name=name, props=pr if "fill" in pr else {"fills": [], **pr})
        if parent:
            p["parent"] = parent
        return add("frame.create", **p)

    COLS, CW, CH, GAP, M, TOP = 4, 560, 328, 24, 80, 216
    Wd = M * 2 + CW * COLS + GAP * (COLS - 1)
    DY = TOP + CH * 7 + GAP * 6 + M
    SW_, SH = 268, 300
    SY = DY + 140 + SH + 80
    EC, ECW, ESH = 12, (Wd - 2 * M - 11 * GAP) / 12, 200  # small cards: columns, width, height
    EY = [SY + 140 + SH * 4 + GAP * 3 + 80]
    for _, chars, _ in extra:
        EY.append(EY[-1] + 140 + math.ceil(len(chars) / EC) * (ESH + GAP) - GAP + 80)
    Hd = EY[-1] - 80 + M

    board = frame(f"{title} Alphabet", 0, 0, Wd, Hd, fill=PANEL)
    add("text.create", text=title, x=M, y=76, parent=board, props=dict(name="Title", fontFamily="Inter", fontStyle="Extra Bold", fontSize=72, fill=BADGE))

    for i in range(26):
        U = chr(65 + i)
        r, c = divmod(i, COLS)
        off = (CW + GAP) if r == 6 else 0
        card = frame(f"{U} / {U.lower()}", M + off + c * (CW + GAP), TOP + r * (CH + GAP), CW, CH, board, fill=CARD, cornerRadius=20)
        for j, (k, nm) in enumerate(((U, "Uppercase"), (U.lower(), "Lowercase"))):
            reg = frame(f"{nm} {k}", j * CW // 2, 0, CW // 2, CH, card)
            d, b, _, _ = outline(k)
            gw = max(236, math.ceil(b[2] - b[0]))
            g = frame(f"Glyph {k}", (CW // 2 - gw) / 2, 112, gw, 176, reg, clip=False)
            cnt = [0]
            tx = (gw - (b[2] - b[0])) / 2 - b[0]

            def f(m):
                v = float(m[0]) + (0 if cnt[0] % 2 else tx)
                cnt[0] += 1
                return f"{v:.3f}"

            add("vector.create", path=re.sub(r"-?\d+\.\d+", f, d), x=0, y=0, parent=g, props=dict(name=f"{k} outline", fill=INK, strokes=[]))
            add("shape.ellipse", x=208, y=24, width=48, height=48, parent=reg, props=dict(name="Badge", fill=BADGE))
            add("text.create", text=k, x=208, y=32, width=48, parent=reg, props=dict(name=f"Latin {k}", fontFamily="Inter", fontStyle="Semi Bold", fontSize=28, lineHeight=32, textAlign="center", fill="#141414"))

    def section(sec_title, y, rows, cols, cw, chars, src, sh=SH, scale=1.0):
        add("text.create", text=sec_title, x=M, y=y, parent=board, props=dict(name=f"{sec_title} title", fontFamily="Inter", fontStyle="Extra Bold", fontSize=72, fill=BADGE))
        sec = frame(sec_title, M, y + 140, Wd - 2 * M, sh * rows + GAP * (rows - 1), board)
        badge = 40 if scale == 1 else 30
        for i, k in enumerate(chars):
            r, c = divmod(i, cols)
            card = frame(f"{sec_title[:-1]} {k}", c * (cw + GAP), r * (sh + GAP), cw, sh, sec, fill=CARD, cornerRadius=20)
            C = fam.outline(k, src[k], 22)
            xs = [p[0] for c_ in C for s in c_ for p in s]
            cnt = [0]
            tx = (cw / scale - (max(xs) - min(xs))) / 2 - min(xs)
            dy = 30 if sec_title == "Digits" else 12 if scale == 1 else 50

            def f(m):
                v = (float(m[0]) + (dy if cnt[0] % 2 else tx)) * scale
                cnt[0] += 1
                return f"{v:.3f}"

            g = frame(f"Glyph {k}", 0, 68 if scale == 1 else 36, cw, 220 if scale == 1 else sh - 36, card, clip=False)
            add("vector.create", path=re.sub(r"-?\d+\.\d+", f, fam.svg(C)), x=0, y=0, parent=g, props=dict(name=f"{k} outline", fill=INK, strokes=[]))
            add("shape.ellipse", x=cw - badge - 20 * scale, y=20 * scale, width=badge, height=badge, parent=card, props=dict(name="Badge", fill=BADGE))
            add("text.create", text=k, x=cw - badge - 20 * scale, y=20 * scale + 6 * badge / 40, width=badge, parent=card, props=dict(name=f"Latin {k}", fontFamily="Inter", fontStyle="Semi Bold", fontSize=24 * badge / 40, lineHeight=28 * badge / 40, textAlign="center", fill="#141414"))

    section("Digits", DY, 1, 10, (Wd - 2 * M - 9 * GAP) / 10, DIGITS, digits(22))
    section("Symbols", SY, 4, 8, SW_, ORDER, fam.sym(22))
    for (name, chars, parts), y in zip(extra, EY):
        section(name, y, math.ceil(len(chars) / EC), EC, ECW, chars, parts, ESH, 0.58)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump(cmds, tf)
        script_path = tf.name
    try:
        os.makedirs(os.path.dirname(figcraft_path), exist_ok=True)
        os.makedirs(os.path.dirname(png_path), exist_ok=True)
        r = subprocess.run([cli, "run", script_path, "--out", figcraft_path], capture_output=True, text=True, check=True)
        res = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
        assert len(res) == len(cmds) and all(x["ok"] for x in res), [x for x in res if not x["ok"]][:3]
        subprocess.run([cli, "render", figcraft_path, "-o", png_path, "--scale", "2"], check=True)
    finally:
        os.unlink(script_path)


def crop_sections(png_path, out_dir):
    """Save the digit and symbol sections of the board as separate previews."""
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    os.makedirs(out_dir, exist_ok=True)
    board = Image.open(png_path)
    scale = board.width / 2472  # 2, unless figcraft-cli had to shrink a board taller than 16384 pixels
    y = 2676  # where Digits starts; then the height of each section
    for name, height in (("digits", 520), ("symbols", 1492), ("more_symbols", 1316)):
        board.crop((0, round(scale * y), board.width, round(scale * (y + height)))).save(os.path.join(out_dir, f"{name}.png"))
        y += height


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", default="Ovelepare")
    ap.add_argument("--figcraft", default=DEFAULT_FIGCRAFT)
    ap.add_argument("--png", default=DEFAULT_ASSET_PNG)
    ap.add_argument("--cli", default=DEFAULT_CLI)
    args = ap.parse_args()
    build_board(args.figcraft, args.png, args.title, args.cli)
    crop_sections(args.png, os.path.dirname(DEFAULT_PREVIEW_PNG))
