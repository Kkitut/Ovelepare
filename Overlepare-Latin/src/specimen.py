"""Extra showcase sections for Overlepare-Latin: accented letters and words from many languages.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import html
import os

from accents import EXTRA_LETTERS
from render_showcase import READY_JS, WEIGHT_NAMES, render_html

WORDS = [
    (100, "Čeština, žluťoučký kůň"),
    (200, "Français, garçon, œuvre"),
    (300, "Español, ¿qué? ¡Mañana!"),
    (400, "Größe, Übermut, „schön“"),
    (500, "Zażółć gęślą jaźń, Łódź"),
    (600, "Ærø, Ålesund, blåbær"),
    (700, "Þór, Ísafjörður, eðli"),
    (800, "İstanbul, ışık, değiş"),
    (900, "București, Rīga, Győr"),
]


def render(family, fonts_dir, out_dir):
    face = "".join(
        f"@font-face{{font-family:'{family}';font-weight:{i * 100};src:url('file://{fonts_dir}/{family}-{i * 100}-{n}.ttf')}}"
        for i, n in enumerate(WEIGHT_NAMES, 1)
    )
    css = face + f"""
    *{{box-sizing:border-box;margin:0}}body{{width:1600px;font-family:Inter,'Noto Sans',sans-serif;color:#F2EFE9}}
    .o{{font-family:'{family}';font-kerning:normal}}h2{{font-size:34px;margin-bottom:34px}}
    .dark{{background:#0E0E0F;padding:84px 100px 92px}}.paper{{background:#EFEBE3;color:#111;padding:84px 100px 92px}}
    .r{{display:grid;grid-template-columns:130px 1fr 330px;align-items:center;border-top:1px solid #2c2c2f;padding:16px 0 20px}}
    .r p{{font-size:62px;line-height:1.3;white-space:nowrap}}.k{{font-size:15px;color:#9a978f}}
    .g{{display:grid;grid-template-columns:repeat(12,1fr);gap:12px}}
    .a{{font-size:62px;line-height:1.45;text-align:center}}
    """
    page = lambda body, name: render_html(f"<!doctype html><meta charset=utf8><style>{css}</style>{body}{READY_JS}", os.path.join(out_dir, name))
    esc = html.escape

    cells = "".join(f'<span class="o a" style="font-weight:500">{c}</span>' for c in EXTRA_LETTERS)
    page(f'<div class=paper><h2>Accented letters</h2><div class=g>{cells}</div></div>', "section_06_accents.png")

    rows = "".join(
        f'<div class=r><span class=k>{w}<br>{WEIGHT_NAMES[w // 100 - 1]}</span><p class=o style="font-weight:{w}">{esc(t)}</p><span class=k>{esc(t)}</span></div>'
        for w, t in WORDS
    )
    page(f"<div class=dark><h2>Languages</h2>{rows}</div>", "section_07_languages.png")
