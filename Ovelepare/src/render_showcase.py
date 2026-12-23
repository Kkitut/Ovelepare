"""Render specimen sheets and individual section showcase PNGs using headless Chrome.

Copyright (c) 2026 Kkitut — Licensed under the SIL Open Font License, Version 1.1.
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import tempfile

from symbols import MORE

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.normpath(os.path.join(SRC_DIR, ".."))
REPO_ROOT = os.path.normpath(os.path.join(BASE_DIR, ".."))
DEFAULT_ASSET_DIR = os.path.join(REPO_ROOT, "assets", "Ovelepare")
DEFAULT_PREVIEW_DIR = os.path.join(REPO_ROOT, "previews", "Ovelepare", "showcase")
WEIGHT_NAMES = ["Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"]
CHROME_BIN = (
    os.environ.get("CHROME_BIN")
    or shutil.which("google-chrome")
    or shutil.which("chromium")
    or shutil.which("chromium-browser")
    or "google-chrome"
)
CHROME = [
    CHROME_BIN, "--headless", "--disable-gpu", "--no-sandbox",
    "--allow-file-access-from-files", "--hide-scrollbars",
    "--force-device-scale-factor=2", "--virtual-time-budget=8000",
]
READY_JS = "<script>document.fonts.ready.then(()=>{document.title='H'+document.body.scrollHeight+' F'+[...document.fonts].filter(f=>f.status=='loaded').length})</script>"


def render_html(html_str, out_png, width=1600):
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_str)
        tmp = tf.name
    try:
        url = "file://" + tmp
        dom = subprocess.run(CHROME + [f"--window-size={width},1200", "--dump-dom", url], capture_output=True, text=True, check=True).stdout
        m = re.search(r"<title>H(\d+) F(\d+)", dom)
        assert m and int(m.group(2)) >= 1, f"Font failed to load for {out_png}: {dom[:200]}"
        subprocess.run(CHROME + [f"--window-size={width},{m.group(1)}", f"--screenshot={os.path.abspath(out_png)}", url], capture_output=True, check=True)
        print("wrote", out_png)
    finally:
        os.unlink(tmp)


def render_all(family="Ovelepare", base_dir=BASE_DIR, showcase_dir=DEFAULT_PREVIEW_DIR):
    fonts_dir = os.path.join(base_dir, "fonts", "static", "ttf")
    os.makedirs(showcase_dir, exist_ok=True)
    face = "".join(
        f"@font-face{{font-family:'{family}';font-weight:{(i+1)*100};src:url('file://{fonts_dir}/{family}-{(i+1)*100}-{n}.ttf')}}"
        for i, n in enumerate(WEIGHT_NAMES)
    )
    base_css = face + f"""
    *{{box-sizing:border-box;margin:0}}
    body{{width:1600px;font-family:Inter,'Noto Sans',sans-serif;color:#F2EFE9;-webkit-font-smoothing:antialiased}}
    .o{{font-family:'{family}';font-kerning:normal}}
    .k{{font-size:15px;letter-spacing:.02em;color:#9a978f}}
    .dark{{background:#0E0E0F}}.dark2{{background:#1A1A1C}}.paper{{background:#EFEBE3;color:#111}}.paper2{{background:#DDD7CB;color:#111}}.red{{background:#E2502B;color:#fff}}
    section{{padding:92px 100px 72px;position:relative}}
    .q{{line-height:1.3;text-wrap:balance}}.by{{letter-spacing:.04em;font-size:32px;margin-top:34px;line-height:1.3}}
    section.first .by{{font-size:38px}}.cap{{text-wrap:pretty;font-size:19px;line-height:1.55;margin-top:44px;max-width:960px;opacity:.74}}
    .w{{position:absolute;top:36px;right:100px;font-size:15px;opacity:.62}}
    """

    quotes = [
        ("quote_01_100_thin.png", 100, "“Hope is the thing with feathers”", "Emily Dickinson", "", "dark first", 112),
        ("quote_02_200_extralight.png", 200, "“To see a World in a Grain of Sand / And a Heaven in a Wild Flower”", "William Blake", "Auguries of Innocence, c. 1803", "paper", 80),
        ("quote_03_300_light.png", 300, "“We are such stuff as dreams are made on, and our little life is rounded with a sleep.”", "William Shakespeare", "The Tempest", "dark", 70),
        ("quote_04_400_regular_dickens.png", 400, "“It was the best of times, it was the worst of times…”", "Charles Dickens", "A Tale of Two Cities, 1859", "paper2", 82),
        ("quote_05_400_regular_shakespeare.png", 400, "“What’s in a name? That which we call a rose by any other name would smell as sweet.”", "William Shakespeare", "Romeo & Juliet", "dark2", 72),
        ("quote_06_500_medium.png", 500, "“To be, or not to be: that is the question.”", "William Shakespeare", "Hamlet", "paper", 94),
        ("quote_07_600_semibold.png", 600, "“Know your own happiness. You want nothing but patience; or give it a more fascinating name, call it hope.”", "Jane Austen", "Sense & Sensibility, 1811", "dark", 62),
        ("quote_08_700_bold_emerson.png", 700, "“A foolish consistency is the hobgoblin of little minds.”", "Ralph Waldo Emerson", "Self-Reliance, 1841", "red", 88),
        ("quote_09_700_bold_verne.png", 700, "20,000 Leagues Under the Sea", "Jules Verne", "1870", "dark2", 104),
        ("quote_10_800_extrabold.png", 800, "“I came; I saw; I conquered.”", "Julius Caesar", "47 BC", "paper", 124),
        ("quote_11_900_black.png", 900, "“O Captain! my Captain!”", "Walt Whitman", "1865", "dark", 146),
    ]
    for fname, w, q, a, t, cls, sz in quotes:
        by = f"— {a}" + (f" ({t})" if t else "")
        wname = WEIGHT_NAMES[w // 100 - 1]
        body = f'<section class="{cls}"><p class="o q" style="font-weight:{w};font-size:{sz}px">{html.escape(q)}</p><p class="o by" style="font-weight:{w}">{html.escape(by)}</p><p class="cap">{html.escape(q)}<br><span>{html.escape(by)}</span></p><p class="w">{w} {wname}</p></section>'
        render_html(f"<!doctype html><meta charset=utf8><style>{base_css}</style>{body}{READY_JS}", os.path.join(showcase_dir, fname))

    upper_cards = [
        (100, ["“THE REST", "IS SILENCE.”"], "WILLIAM SHAKESPEARE (HAMLET)", ("#0E0E0F", "#F2EFE9"), 136, 0.10, ""),
        (300, ["“I THINK,", "THEREFORE I AM.”"], "RENE DESCARTES, 1637", ("#EFEBE3", "#111"), 108, 0.085, ""),
        (500, ["“SHALL I COMPARE", "THEE TO A", "SUMMER’S DAY?”"], "WILLIAM SHAKESPEARE (SONNET 18, 1609)", ("#1A1A1C", "#F2EFE9"), 102, 0.075, ""),
        (700, ["“GIVE ME LIBERTY,", "OR GIVE ME DEATH!”"], "PATRICK HENRY, 1775", ("#E2502B", "#fff"), 102, 0.07, ""),
        (800, ["“ONE SMALL STEP", "FOR MAN, ONE", "GIANT LEAP", "FOR MANKIND.”"], "NEIL ARMSTRONG (APOLLO 11: 20-07-1969)", ("#EFEBE3", "#111"), 104, 0.065, ""),
        (900, ["SPHINX OF", "BLACK QUARTZ,", "JUDGE MY VOW!"], "PANGRAM: A–Z / 0–9", ("#0E0E0F", "#F2EFE9"), 124, 0.06, "0123456789|&?!@#%*+=()[]|.,:;'\"‘’“”…-–_/\\<>"),
    ]
    for idx, (w, lines, attr, (bg, fg), sz, tr, extra) in enumerate(upper_cards, 1):
        nm = WEIGHT_NAMES[w // 100 - 1]
        ex = "".join('<p class="o x">' + "".join(f"<span>{html.escape(c)}</span>" for c in row) + "</p>" for row in extra.split("|")) if extra else ""
        uc_html = f"""<!doctype html><meta charset=utf8><style>{face}*{{box-sizing:border-box;margin:0}}html,body{{background:{bg}}}
body{{width:1600px;padding:104px 100px 68px;position:relative;color:{fg};font-family:Inter,'Noto Sans',sans-serif}}
.o{{font-family:'{family}';font-weight:{w};font-kerning:normal;white-space:nowrap}}.q{{font-size:{sz}px;line-height:1.32;letter-spacing:{tr}em;word-spacing:.08em}}
.x{{font-size:92px;line-height:1.3;display:flex;justify-content:space-between}}.q+.x{{margin-top:44px;padding-top:36px;border-top:1px solid #38383b}}
.by{{font-size:34px;letter-spacing:.1em;margin-top:44px;line-height:1.3}}.cap{{font-size:19px;line-height:1.6;margin-top:46px;opacity:.72;letter-spacing:.02em}}
.w{{position:absolute;top:38px;right:100px;font-size:15px;opacity:.65}}</style>
<p class=w>{w} {nm}</p><p class="o q">{'<br>'.join(map(html.escape, lines))}</p>{ex}<p class="o by">— {html.escape(attr)}</p><p class=cap>{html.escape(' '.join(lines))}{'<br>'+html.escape(extra.replace('|', '  ')) if extra else ''}<br>— {html.escape(attr)}</p>{READY_JS}"""
        render_html(uc_html, os.path.join(showcase_dir, f"uppercase_{idx:02d}_{w}_{nm.lower()}.png"))

    spec_css = base_css + f"""
    .pad{{padding:84px 100px 92px;background:#0E0E0F}}
    h1{{font:900 150px/1.1 '{family}';margin-bottom:14px}}.sub{{font-size:22px;color:#9a978f;margin-bottom:60px}}
    .r{{display:grid;grid-template-columns:130px 1fr;align-items:center;border-top:1px solid #2c2c2f;padding:19px 0 23px}}.r p{{font-size:68px;line-height:1.2;white-space:nowrap}}
    .lat{{color:#9a978f;font-size:19px;padding:20px 0 0 130px;border-top:1px solid #2c2c2f}}.p{{background:#EFEBE3;color:#111;padding:84px 100px}}
    .al p{{font-size:92px;line-height:1.36;white-space:nowrap;display:flex;justify-content:space-between}}h2{{font-size:34px;font-weight:700;margin:0 0 34px}}
    .d{{display:flex;justify-content:space-between}}.r .d{{font-size:86px}}.g{{display:grid;grid-template-columns:repeat(8,1fr);gap:16px}}
    .c{{background:#1A1A1C;border-radius:12px;height:172px;position:relative;text-align:center;padding-top:32px}}.c b{{font-weight:700;font-size:84px;line-height:1.2}}
    .c i{{position:absolute;right:14px;top:8px;font-style:normal;color:#9a978f;font-size:18px}}.st{{margin-top:56px}}.st p{{display:flex;justify-content:space-between;font-size:96px;line-height:1.36;white-space:nowrap}}
    """
    pan = "The quick brown fox jumps"
    rows = "".join(f'<div class="r"><span class="k">{(i+1)*100}<br>{n}</span><p class="o" style="font-weight:{(i+1)*100}">{pan}</p></div>' for i, n in enumerate(WEIGHT_NAMES))
    render_html(f'<!doctype html><meta charset=utf8><style>{spec_css}</style><div class=pad><h1>{family}</h1><p class=sub>{family}, nine weights from 100 Thin to 900 Black</p>{rows}<p class=lat>{pan}</p></div>{READY_JS}', os.path.join(showcase_dir, "section_01_weights_pangram.png"))

    al = "".join(f'<p class="o" style="font-weight:{w}">{"".join("<span>"+c+"</span>" for c in t)}</p>' for w, t in ((300, "ABCDEFGHIJKLM"), (300, "NOPQRSTUVWXYZ"), (700, "abcdefghijklm"), (700, "nopqrstuvwxyz")))
    render_html(f'<!doctype html><meta charset=utf8><style>{spec_css}</style><div class="p al">{al}</div>{READY_JS}', os.path.join(showcase_dir, "section_02_alphabet_overview.png"))

    dg = "".join(f'<div class="r"><span class="k">{(i+1)*100}<br>{n}</span><p class="o d" style="font-weight:{(i+1)*100}">{"".join("<span>"+c+"</span>" for c in "0123456789")}</p></div>' for i, n in enumerate(WEIGHT_NAMES))
    render_html(f'<!doctype html><meta charset=utf8><style>{spec_css}</style><div class=pad><h2>Digits (100–900)</h2>{dg}<p class=lat>0123456789</p></div>{READY_JS}', os.path.join(showcase_dir, "section_03_digits_weights.png"))

    sy_list = list(".,!?:;'\"-–—()[]/\\&+=*#@%_<>‘’“”…")
    sy = "".join(f'<div class="c"><b class="o">{html.escape(c)}</b><i>{html.escape(c)}</i></div>' for c in sy_list)
    st = "".join(f'<p class="o" style="font-weight:{w}">{"".join("<span>"+html.escape(c)+"</span>" for c in "!?&@#%*()[]<>+=;:/")}</p>' for w in (100, 300, 500, 700, 900))
    render_html(f'<!doctype html><meta charset=utf8><style>{spec_css}</style><div class=pad><h2>Symbols</h2><div class=g>{sy}</div><div class=st>{st}</div></div>{READY_JS}', os.path.join(showcase_dir, "section_04_symbols_weights.png"))

    more_css = spec_css + ".g{grid-template-columns:repeat(12,1fr);gap:12px}.c{height:128px;padding-top:26px}.c b{font-size:60px;line-height:1.3}.c i{right:10px;top:5px;font-size:15px}.st p{font-size:74px;line-height:1.4}"
    cards = "".join(f'<div class="c"><b class="o">{html.escape(c)}</b><i>{html.escape(c)}</i></div>' for c in MORE)
    st = "".join(f'<p class="o" style="font-weight:{w}">{"".join("<span>"+html.escape(c)+"</span>" for c in "$€£¥¢{}«»§¶©®±×÷≠≤∞→★")}</p>' for w in (100, 300, 500, 700, 900))
    render_html(f'<!doctype html><meta charset=utf8><style>{more_css}</style><div class=pad><h2>More symbols</h2><div class=g>{cards}</div><div class=st>{st}</div></div>{READY_JS}', os.path.join(showcase_dir, "section_05_more_symbols.png"))


def stack(showcase_dir, prefix, out):
    """Join the cards whose name starts with prefix top to bottom."""
    from PIL import Image

    images = [Image.open(os.path.join(showcase_dir, f)).convert("RGB") for f in sorted(os.listdir(showcase_dir)) if f.startswith(prefix)]
    sheet = Image.new("RGB", (images[0].width, sum(i.height for i in images)))
    y = 0
    for i in images:
        sheet.paste(i, (0, y))
        y += i.height
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="Ovelepare")
    ap.add_argument("--dir", default=BASE_DIR)
    ap.add_argument("--out", default=DEFAULT_PREVIEW_DIR)
    ap.add_argument("--assets", default=DEFAULT_ASSET_DIR)
    args = ap.parse_args()
    render_all(args.family, args.dir, args.out)
    stack(args.out, "section_", os.path.join(args.assets, "weights_specimen.png"))
