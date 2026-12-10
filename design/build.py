"""Génère les visuels du README (assets/*.svg).

    pip install fonttools brotli
    python design/build.py

Chaque visuel existe en 4 variantes : clair / sombre × large / étroit (mobile).
Les polices sont embarquées (sous-ensemble des seuls caractères utilisés) :
un SVG affiché dans <img> ne peut pas charger de police externe.
"""

import base64
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "design" / "fonts"
OUT = ROOT / "assets"

# ── Jetons ──────────────────────────────────────────────────────────────
THEMES = {
    "light": {"bg": "#F7F6F2", "ink": "#121212", "muted": "#6E6D68", "rule": "#DEDCD5", "accent": "#FF4D00"},
    "dark": {"bg": "#0E0E0D", "ink": "#F2F1EC", "muted": "#8C8B85", "rule": "#2A2A27", "accent": "#FF5A1F"},
}

FACES = {
    "serif": ("Serif", "instrument-serif-latin-400-normal.woff2", "normal", 400),
    "serif-i": ("Serif", "instrument-serif-latin-400-italic.woff2", "italic", 400),
    "sans": ("Sans", "inter-latin-400-normal.woff2", "normal", 400),
    "sans-m": ("Sans", "inter-latin-500-normal.woff2", "normal", 500),
    "mono": ("Mono", "jetbrains-mono-latin-400-normal.woff2", "normal", 400),
}


def font_face(key: str, text: str) -> str:
    family, file, style, weight = FACES[key]
    font = TTFont(FONTS / file)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (
        f"@font-face{{font-family:{family};font-style:{style};font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    )


def svg(w: int, h: int, theme: dict, body: str, texts: dict, card: bool = True) -> str:
    bg = f'<rect width="{w}" height="{h}" rx="20" fill="{theme["bg"]}"/>' if card else ""
    faces = "".join(font_face(k, t) for k, t in texts.items() if t)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<style>{faces}
.serif{{font-family:Serif,Georgia,serif;fill:{theme['ink']}}}
.it{{font-style:italic;fill:{theme['accent']}}}
.sans{{font-family:Sans,Helvetica,Arial,sans-serif;fill:{theme['ink']}}}
.mono{{font-family:Mono,ui-monospace,monospace;fill:{theme['muted']};letter-spacing:.08em}}
.ink{{fill:{theme['ink']}}}
</style>
{bg}
{body}
</svg>
"""


def line(x1, y1, x2, y2, theme):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{theme["rule"]}" stroke-width="1.5"/>'


def dot(cx, cy, theme, r=6):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{theme["accent"]}"/>'


# ── Hero ────────────────────────────────────────────────────────────────
TOP_L = "LÉO BERNARD"
TOP_R = "DÉVELOPPEUR FULL-STACK · DESIGNER UX/UI"
H1 = "Je conçois, je code,"
H2A, H2B = "je mets en ", "ligne."
META = [("AUJOURD'HUI", "Full-stack chez PERFMANAGER"), ("FORMATION", "Master Informatique"), ("BASÉ EN", "France")]


def hero(theme: dict, narrow: bool) -> str:
    t = theme
    mono_txt = TOP_L + TOP_R + "".join(k for k, _ in META) + "01234567890"
    sans_txt = "".join(v for _, v in META)
    texts = {"serif": H1 + H2A, "serif-i": H2B, "mono": mono_txt, "sans": sans_txt}

    if not narrow:
        w, h, p = 1200, 520, 64
        b = [
            dot(p + 6, 74, t),
            f'<text x="{p + 24}" y="80" class="mono" font-size="15">{TOP_L}</text>',
            f'<text x="{w - p}" y="80" class="mono" font-size="15" text-anchor="end">{TOP_R}</text>',
            line(p, 112, w - p, 112, t),
            f'<text x="{p - 4}" y="250" class="serif" font-size="112" letter-spacing="-2">{H1}</text>',
            f'<text x="{p - 4}" y="360" class="serif" font-size="112" letter-spacing="-2">{H2A}<tspan class="it">{H2B}</tspan></text>',
            line(p, 412, w - p, 412, t),
        ]
        col = (w - 2 * p) / 3
        for i, (k, v) in enumerate(META):
            x = p + i * col
            b.append(f'<text x="{x}" y="452" class="mono" font-size="13">{k}</text>')
            b.append(f'<text x="{x}" y="482" class="sans" font-size="20">{v}</text>')
    else:
        w, h, p = 720, 900, 48
        b = [
            dot(p + 6, 70, t),
            f'<text x="{p + 24}" y="76" class="mono" font-size="20">{TOP_L}</text>',
            line(p, 112, w - p, 112, t),
            f'<text x="{p - 3}" y="250" class="serif" font-size="96" letter-spacing="-1.5">Je conçois,</text>',
            f'<text x="{p - 3}" y="345" class="serif" font-size="96" letter-spacing="-1.5">je code,</text>',
            f'<text x="{p - 3}" y="440" class="serif" font-size="96" letter-spacing="-1.5">{H2A.strip()}</text>',
            f'<text x="{p - 3}" y="535" class="serif" font-size="96" letter-spacing="-1.5"><tspan class="it">{H2B}</tspan></text>',
            f'<text x="{p}" y="596" class="mono" font-size="18">DÉVELOPPEUR FULL-STACK</text>',
            f'<text x="{p}" y="626" class="mono" font-size="18">DESIGNER UX/UI</text>',
            line(p, 668, w - p, 668, t),
        ]
        for i, (k, v) in enumerate(META):
            y = 712 + i * 62
            b.append(f'<text x="{p}" y="{y}" class="mono" font-size="16">{k}</text>')
            b.append(f'<text x="{w - p}" y="{y}" class="sans" font-size="24" text-anchor="end">{v}</text>')
        texts["mono"] += "DÉVELOPPEUR FULL-STACKDESIGNER UX/UI"
    return svg(w, h, t, "\n".join(b), texts)


# ── Intertitres de section ──────────────────────────────────────────────
SECTIONS = {
    "projets": ("01", "Projets", "Ce que je construis en ce moment"),
    "parcours": ("02", "Parcours", "Où j'ai appris le métier"),
    "outils": ("03", "Outils", "Ce que j'utilise au quotidien"),
    "chiffres": ("04", "Chiffres", "Dépôts publics et privés, mis à jour chaque jour"),
}


def section(theme: dict, narrow: bool, num: str, title: str, sub: str) -> str:
    t = theme
    texts = {"mono": num + sub.upper(), "serif": title}
    if not narrow:
        w, h, p = 1200, 150, 64
        b = [
            line(p, 30, w - p, 30, t),
            f'<text x="{p}" y="72" class="mono" font-size="14">{num}</text>',
            f'<text x="{p + 64}" y="112" class="serif" font-size="64" letter-spacing="-1">{title}</text>',
            f'<text x="{w - p}" y="112" class="mono" font-size="14" text-anchor="end">{sub.upper()}</text>',
        ]
    else:
        w, h, p = 720, 210, 48
        b = [
            line(p, 30, w - p, 30, t),
            f'<text x="{p}" y="80" class="mono" font-size="18">{num}</text>',
            f'<text x="{p}" y="150" class="serif" font-size="76" letter-spacing="-1">{title}</text>',
            f'<text x="{p}" y="190" class="mono" font-size="16">{sub.upper()}</text>',
        ]
    return svg(w, h, t, "\n".join(b), texts, card=False)


def main():
    OUT.mkdir(exist_ok=True)
    for mode, theme in THEMES.items():
        for narrow in (False, True):
            size = "narrow" if narrow else "wide"
            (OUT / f"hero-{mode}-{size}.svg").write_text(hero(theme, narrow), encoding="utf-8")
            for slug, (num, title, sub) in SECTIONS.items():
                (OUT / f"{slug}-{mode}-{size}.svg").write_text(section(theme, narrow, num, title, sub), encoding="utf-8")
    print("ok:", len(list(OUT.glob("*.svg"))), "fichiers")


if __name__ == "__main__":
    main()
